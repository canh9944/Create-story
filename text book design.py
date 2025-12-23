import os
import sys
import random
import threading
from tkinter import *
from tkinter import filedialog, colorchooser, messagebox, ttk
from PIL import Image, ImageDraw, ImageFont

class BookMakerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Book Maker")
        self.root.geometry("750x750")
        self.root.resizable(False, False)

        self.image_folder = ""
        self.text_file = ""
        self.output_folder = ""
        self.font_path = ""
        self.text_color = "#000000"
        self.bubble_color = "#FFFFFF"
        self.font_size_var = IntVar(value=42)
        self.stop_flag = False

        main_frame = Frame(root)
        main_frame.pack(expand=True)

        # ===== ONE-ROW SELECTORS =====
        self.section(main_frame, "Select Image Folder", self.select_image_folder)
        self.lbl_img = self.section_label

        self.section(main_frame, "Select Text File", self.select_text_file)
        self.lbl_txt = self.section_label

        self.section(main_frame, "Select Output Folder", self.select_output_folder)
        self.lbl_out = self.section_label

        self.section(main_frame, "Choose Font", self.select_font)
        self.lbl_font = self.section_label
        self.lbl_font.config(text="Default Font")

        self.section(main_frame, "Choose Text Color", self.select_color)
        self.lbl_color = self.section_label
        self.lbl_color.config(text=self.text_color)

        # ===== FONT SIZE =====
        size_frame = Frame(main_frame)
        size_frame.pack(pady=5)
        Label(size_frame, text="Font Size:").pack(side=LEFT, padx=5)
        Spinbox(size_frame, from_=10, to=200, textvariable=self.font_size_var, width=5).pack(side=LEFT)

        # ===== RANDOM POSITION CHECKBOX =====
        self.use_random = BooleanVar(value=False)
        ttk.Checkbutton(main_frame, text="Random Text Position", variable=self.use_random).pack(pady=5)

        # ===== BUBBLE CHECKBOX =====
        self.use_bubble = BooleanVar(value=True)
        ttk.Checkbutton(main_frame, text="Create Bubble Around Text", variable=self.use_bubble).pack(pady=5)

        # ===== START / STOP BUTTONS =====
        frame_buttons = Frame(main_frame)
        frame_buttons.pack(pady=10)
        ttk.Button(frame_buttons, text="START", command=self.start_process).grid(row=0, column=0, padx=10)
        ttk.Button(frame_buttons, text="STOP", command=self.stop_process).grid(row=0, column=1, padx=10)

        # ===== LOG AREA =====
        frame_log = LabelFrame(main_frame, text="Log", padx=10, pady=10)
        frame_log.pack(fill="both", expand=True, padx=20, pady=10)
        self.log_text = Text(frame_log, height=12, state="disabled", bg="#f4f4f4")
        self.log_text.pack(fill="both", expand=True)

    # ONE-ROW SECTION GENERATOR
    def section(self, parent, btn_text, command):
        row = Frame(parent)
        row.pack(fill="x", pady=5)
        btn = ttk.Button(row, text=btn_text, width=22, command=command)
        btn.pack(side=LEFT, padx=10)
        self.section_label = Label(row, text="None selected", anchor="w", width=45)
        self.section_label.pack(side=LEFT, padx=10)

    def log(self, msg):
        self.log_text.config(state="normal")
        self.log_text.insert(END, msg + "\n")
        self.log_text.config(state="disabled")
        self.log_text.see(END)

    # FILE / COLOR / FONT SELECTORS
    def select_image_folder(self):
        self.image_folder = filedialog.askdirectory()
        self.lbl_img.config(text=self.image_folder or "None selected")

    def select_text_file(self):
        self.text_file = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        self.lbl_txt.config(text=self.text_file or "None selected")

    def select_output_folder(self):
        self.output_folder = filedialog.askdirectory()
        self.lbl_out.config(text=self.output_folder or "None selected")

    def select_font(self):
        self.font_path = filedialog.askopenfilename(filetypes=[("Font Files", "*.ttf *.otf")])
        if self.font_path:
            self.lbl_font.config(text=os.path.basename(self.font_path))

    def select_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.text_color = color
            self.lbl_color.config(text=color)
    # START / STOP PROCESS
    def start_process(self):
        self.stop_flag = False
        threading.Thread(target=self.process_images, daemon=True).start()
        self.log("🚀 Processing started...")

    def stop_process(self):
        self.stop_flag = True
        self.log("🛑 Stop requested...")

    def wrap_text(self, draw, text, font, max_width):
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            line_width = bbox[2] - bbox[0]

            if line_width <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

        return lines

    # MAIN IMAGE PROCESSING
    def process_images(self):
        if not self.image_folder or not self.text_file or not self.output_folder:
            messagebox.showerror("Error", "Please select all required folders/files.")
            return
        
        try:
            with open(self.text_file, "r", encoding="utf-8") as f:
                lines = [l.strip() for l in f.readlines() if l.strip()]

            images = sorted([f for f in os.listdir(self.image_folder)
                             if f.lower().endswith((".jpg", ".png", ".jpeg"))])

            for i, (text_line, img_name) in enumerate(zip(lines, images)):

                if self.stop_flag:
                    self.log("🛑 Stopped by user.")
                    return

                img_path = os.path.join(self.image_folder, img_name)
                img = Image.open(img_path).convert("RGBA")
                max_text_width = img.width - 140
                draw = ImageDraw.Draw(img)
                parts = text_line.split(";")

                size = self.font_size_var.get()
                try:
                    if self.font_path:
                        fnt = ImageFont.truetype(self.font_path, size)
                    else:
                        if sys.platform.startswith("win"):
                            default_font_path = "C:/Windows/Fonts/arial.ttf"
                        elif sys.platform.startswith("darwin"):
                            default_font_path = "/System/Library/Fonts/Supplemental/Arial.ttf"
                        else:
                            default_font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
                        fnt = ImageFont.truetype(default_font_path, size)
                except:
                    fnt = ImageFont.load_default()

                # Random or fixed starting position
                if self.use_random.get():
                    first_bbox = draw.textbbox((0, 0), parts[0], font=fnt)
                    w0 = first_bbox[2] - first_bbox[0]
                    h0 = first_bbox[3] - first_bbox[1]
                    max_x = max(20, img.width - w0 - 20)
                    max_y = max(20, img.height - h0*len(parts) - 20)
                    x_start = random.randint(20, max_x)
                    y_start = random.randint(20, max_y)
                else:
                    x_start = 70
                    y_start = 850

                y_offset = y_start
                padding = 10
                for part in parts:
                    wrapped_lines = self.wrap_text(draw, part, fnt, max_text_width)

                    line_heights = []
                    line_widths = []

                    for line in wrapped_lines:
                        bbox = draw.textbbox((0, 0), line, font=fnt)
                        line_widths.append(bbox[2] - bbox[0])
                        line_heights.append(bbox[3] - bbox[1])

                    text_width = max(line_widths)
                    text_height = sum(line_heights) + (len(wrapped_lines) - 1) * 5

                    x = x_start
                    y = y_offset

                    if self.use_bubble.get():
                        bubble_coords = [
                            x - padding,
                            y - padding,
                            x + text_width + padding,
                            y + text_height + padding
                        ]
                        draw.rounded_rectangle(
                            bubble_coords,
                            radius=15,
                            fill=self.bubble_color
                        )

                    # draw wrapped lines
                    line_y = y
                    for line in wrapped_lines:
                        draw.text((x, line_y), line, fill=self.text_color, font=fnt)
                        bbox = draw.textbbox((0, 0), line, font=fnt)
                        line_y += (bbox[3] - bbox[1]) + 5

                    y_offset += text_height + padding * 2 + 10


                output_path = os.path.join(self.output_folder, f"page_{i+1}.png")
                img.save(output_path)
                self.log(f"✔ Saved: {output_path}")

            self.log("🎉 Completed!")

        except Exception as e:
            self.log(f"❌ ERROR: {e}")
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = Tk()
    app = BookMakerGUI(root)
    root.mainloop()
