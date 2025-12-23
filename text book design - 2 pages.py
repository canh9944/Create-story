import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import pandas as pd
from PIL import Image, ImageTk
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
import textwrap
from reportlab.lib.utils import simpleSplit
import re

PAGE_WIDTH, PAGE_HEIGHT = A4

# ---------------- GUI ---------------- #

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', s)]

class StoryBookGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("📘 Storybook PDF Generator")
        self.root.geometry("760x560")

        self.csv_path = tk.StringVar()
        self.image_folder = tk.StringVar()
        self.output_folder = tk.StringVar()

        self.title_font_size = tk.IntVar(value=32)
        self.story_font_size = tk.IntVar(value=16)
        self.text_align = tk.StringVar(value="left")

        self.build_ui()

    # ---------------- UI ---------------- #

    def build_ui(self):
        self.row("CSV File:", self.csv_path, self.browse_csv)
        self.row("Image Folder:", self.image_folder, self.browse_images)
        self.row("Output Folder:", self.output_folder, self.browse_output)

        self.number_row("Title Font Size:", self.title_font_size)
        self.number_row("Story Font Size:", self.story_font_size)

        self.align_row()

        btns = tk.Frame(self.root)
        btns.pack(pady=10)

        tk.Button(btns, text="👀 Preview Spread", command=self.preview, width=20).pack(side="left", padx=5)
        tk.Button(btns, text="📄 Generate PDF", command=self.generate_pdf, bg="#4CAF50", fg="white", width=20).pack(side="left", padx=5)

        self.log_box()

    def row(self, label, var, cmd):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=4)
        tk.Label(frame, text=label, width=15, anchor="w").pack(side="left")
        tk.Entry(frame, textvariable=var, width=50).pack(side="left")
        tk.Button(frame, text="Browse", command=cmd).pack(side="left")

    def number_row(self, label, var):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=4)
        tk.Label(frame, text=label, width=15, anchor="w").pack(side="left")
        tk.Entry(frame, textvariable=var, width=10).pack(side="left")

    def align_row(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=4)
        tk.Label(frame, text="Text Align:", width=15, anchor="w").pack(side="left")
        for opt in ("left", "center", "justify"):
            ttk.Radiobutton(frame, text=opt.title(), value=opt, variable=self.text_align).pack(side="left")

    def log_box(self):
        tk.Label(self.root, text="Logs").pack(anchor="w", padx=10)
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10)
        self.log_text = tk.Text(frame, height=10)
        self.log_text.pack(side="left", fill="both", expand=True)
        ttk.Scrollbar(frame, command=self.log_text.yview).pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=lambda *a: None)

    def log(self, msg):
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")

    # ---------------- Browsers ---------------- #

    def browse_csv(self):
        self.csv_path.set(filedialog.askopenfilename(filetypes=[("CSV", "*.csv")]))
        self.log("CSV selected")

    def browse_images(self):
        self.image_folder.set(filedialog.askdirectory())
        self.log("Image folder selected")

    def browse_output(self):
        self.output_folder.set(filedialog.askdirectory())
        self.log("Output folder selected")

    # ---------------- Preview ---------------- #

    def preview(self):
        try:
            df = pd.read_csv(self.csv_path.get())
            img_files = sorted(
    os.listdir(self.image_folder.get()),
    key=natural_sort_key
)

            img = Image.open(os.path.join(self.image_folder.get(), img_files[0]))
            img.thumbnail((400, 520))

            win = tk.Toplevel(self.root)
            win.title("Two-Page Preview")

            canvas = tk.Canvas(win, width=800, height=550, bg="white")
            canvas.pack()

            photo = ImageTk.PhotoImage(img)
            canvas.image = photo
            canvas.create_image(200, 275, image=photo)

            text = df.iloc[0]["Story"]
            
            anchor = "w"
            x = 430

            if self.text_align.get() == "center":
                anchor = "center"
                x = 600

            canvas.create_text(
                x, 275,
                width=350,
                text=text,
                font=("Arial", self.story_font_size.get()),
                justify=self.text_align.get(),
                anchor=anchor
            )

            self.log("Preview opened")

        except Exception as e:
            messagebox.showerror("Preview Error", str(e))
            self.log(f"Preview error: {e}")

    # ---------------- PDF ---------------- #

    def auto_fit_font(self, canvas, text, max_height, start_font_size, max_width):
        font_size = start_font_size

        while font_size > 8:
            canvas.setFont("Helvetica", font_size)
            lines = simpleSplit(text, "Helvetica", font_size, max_width)
            total_height = len(lines) * (font_size + 4)

            if total_height <= max_height:
                return font_size, lines

            font_size -= 1

        return font_size, lines


    def generate_pdf(self):
        TEXT_PADDING_X = 3 * cm   # left & right padding
        TEXT_PADDING_TOP = 5 * cm
        TEXT_PADDING_BOTTOM = 3 * cm
        try:
            df = pd.read_csv(self.csv_path.get())
            images = sorted(
    os.listdir(self.image_folder.get()),
    key=natural_sort_key
)
            output = os.path.join(self.output_folder.get(), "storybook.pdf")

            c = canvas.Canvas(output, pagesize=A4)

            # ✅ EMPTY FIRST PAGE
            c.showPage()    
            for i, row in df.iterrows():
                self.log(f"Rendering page {i+1}")

                # ---------------- IMAGE PAGE ----------------
                img = Image.open(os.path.join(self.image_folder.get(), images[i]))
                img.thumbnail((PAGE_WIDTH - 2*cm, PAGE_HEIGHT - 2*cm))

                c.drawImage(
                    ImageReader(img),
                    (PAGE_WIDTH - img.width) / 2,
                    (PAGE_HEIGHT - img.height) / 2
                )
                c.showPage()

                # ---------------- TEXT PAGE ----------------
                center_x = PAGE_WIDTH / 2
                text_width = PAGE_WIDTH - 2 * TEXT_PADDING_X

                # Title
                c.setFont("Helvetica-Bold", self.title_font_size.get())
                c.drawCentredString(
                    center_x,
                    PAGE_HEIGHT - 3 * cm,
                    str(row["Title"])
                )

                # Auto-fit story inside padded area
                max_height = PAGE_HEIGHT - TEXT_PADDING_TOP - TEXT_PADDING_BOTTOM
                font_size, lines = self.auto_fit_font(
                    c,
                    str(row["Story"]),
                    max_height,
                    self.story_font_size.get(),
                    text_width
                )

                c.setFont("Helvetica", font_size)
                line_height = font_size + 4

                y = PAGE_HEIGHT - TEXT_PADDING_TOP

                # Story (CENTERED with padding)
                align = self.text_align.get()
                for line in lines:
                    if align == "left":
                        c.drawString(TEXT_PADDING_X, y, line)

                    elif align == "center":
                        c.drawCentredString(center_x, y, line)

                    elif align == "right":
                        c.drawRightString(PAGE_WIDTH - TEXT_PADDING_X, y, line)

                    elif align == "justify":
                        # fallback (ReportLab has no true justify)
                        c.drawString(TEXT_PADDING_X, y, line)

                    y -= line_height

                c.showPage()

            c.save()
            messagebox.showinfo("Done", f"PDF saved:\n{output}")
            self.log("PDF generation completed")

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.log(f"Error: {e}")

# ---------------- RUN ---------------- #

if __name__ == "__main__":
    root = tk.Tk()
    StoryBookGUI(root)
    root.mainloop()
