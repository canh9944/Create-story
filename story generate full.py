import tkinter as tk
from tkinter import filedialog, messagebox
from openai import OpenAI
import pandas as pd
import threading
import os
import json
import os

MODEL = "gpt-4o-mini"
API_KEY = os.getenv("API_KEY")

stop_event = threading.Event()

def log_message(log_text, message, type="info"):
    colors = {"info": "black", "success": "green", "error": "red", "warning": "orange"}
    log_text.insert(tk.END, message + "\n", type)
    log_text.tag_config(type, foreground=colors.get(type, "black"))
    log_text.see(tk.END)

def build_prompt(story_idea, pages):
    return f"""
Create a complete story of {pages} pages based on the idea: "{story_idea}".
Return the result in strict JSON format as an array of pages.

Each page should have:
- "Page": the page number
- "Story": the story text for that page (concise, creative, suitable for children/teens)
- "ImagePrompt": a vivid and detail description about the page, suitable for generating a coloring-book-style illustration

Respond ONLY in JSON, without any extra text, like this:
[
  {{
    "Page": 1,
    "Story": "...",
    "ImagePrompt": "..."
  }},
  {{
    "Page": 2,
    "Story": "...",
    "ImagePrompt": "..."
  }}
]
"""

def run_story_api(input_idea, output_folder, log_text, pages):
    log_message(log_text, f"🚀 Generating {pages}-page story for idea: {input_idea}", "info")
    client = OpenAI(api_key=API_KEY)

    try:
        prompt = build_prompt(input_idea, pages)
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        text = response.choices[0].message.content.strip()
        story_data = json.loads(text)  # parse JSON array of pages
        log_message(log_text, f"✅ Story generated successfully", "success")

        # Save to CSV
        os.makedirs(output_folder, exist_ok=True)
        output_csv = os.path.join(output_folder, f"{input_idea}.csv")
        df = pd.DataFrame(story_data)
        df.to_csv(output_csv, index=False, encoding='utf-8-sig')
        log_message(log_text, f"💾 Story + image prompts saved to {output_csv}", "success")
        messagebox.showinfo("Done", f"Story saved to {output_csv}")

    except json.JSONDecodeError as e:
        log_message(log_text, f"❌ JSON parse error: {e}", "error")
        messagebox.showerror("Error", f"Failed to parse API response as JSON: {e}")
    except Exception as e:
        log_message(log_text, f"❌ Error generating story: {e}", "error")
        messagebox.showerror("Error", f"Failed to generate story: {e}")

def choose_folder():
    folder = filedialog.askdirectory()
    if folder:
        output_folder_var.set(folder)

def generate_story():
    stop_event.clear()
    story_idea = story_idea_entry.get().strip()
    pages = int(pages_entry.get().strip() or 3)
    output_folder = output_folder_var.get().strip()
    if not story_idea:
        messagebox.showerror("Error", "Please enter a story idea.")
        return
    if not output_folder:
        messagebox.showerror("Error", "Please choose an output folder.")
        return

    threading.Thread(target=run_story_api, args=(story_idea, output_folder, log_text, pages), daemon=True).start()

def stop_generation():
    stop_event.set()
    log_message(log_text, "🛑 Stop signal sent!", "warning")

# --- GUI ---
root = tk.Tk()
root.title("📝 Full Story + Image Prompt Generator")
root.geometry("650x500")

tk.Label(root, text="Story Idea:").pack(anchor="w", padx=10, pady=5)
story_idea_entry = tk.Entry(root, width=60)
story_idea_entry.pack(padx=10)

tk.Label(root, text="Number of Pages:").pack(anchor="w", padx=10, pady=5)
pages_entry = tk.Entry(root, width=10)
pages_entry.insert(0, "3")
pages_entry.pack(padx=10)

output_folder_var = tk.StringVar()
frame_folder = tk.Frame(root)
frame_folder.pack(pady=5, fill="x", padx=10)
tk.Label(frame_folder, text="Output Folder:").pack(side="left")
tk.Entry(frame_folder, textvariable=output_folder_var, width=40).pack(side="left", padx=5)
tk.Button(frame_folder, text="Browse", command=choose_folder).pack(side="left")

frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)
tk.Button(frame_buttons, text="Generate Story", command=generate_story, bg="#4CAF50", fg="white", width=20).pack(side="left", padx=10)
tk.Button(frame_buttons, text="🛑 Stop", command=stop_generation, bg="#f44336", fg="white", width=20).pack(side="left", padx=10)

tk.Label(root, text="Logs:").pack(anchor="w", padx=10)
log_text = tk.Text(root, height=20, width=80)
log_text.pack(padx=10, pady=5)

root.mainloop()
