import asyncio
import threading
import customtkinter as ctk
import edge_tts
import os
import re

# Initialize UI appearance
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class EdgeTTSPro(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Setup ---
        self.title("Edge TTS - Tamil & English Pro")
        self.geometry("700x750")
        
        # --- UI Layout ---
        self.label = ctk.CTkLabel(self, text="AI Voice Generator", font=("Arial", 24, "bold"))
        self.label.pack(pady=20)

        # 1. Text Input Area
        self.textbox = ctk.CTkTextbox(self, width=600, height=250, font=("Arial", 14))
        self.textbox.pack(pady=10)
        self.textbox.insert("0.0", "Paste your text here (Tamil or English).")

        # 2. Voice Selection Frame
        self.voice_frame = ctk.CTkFrame(self)
        self.voice_frame.pack(pady=10, padx=20, fill="x")
        
        self.voice_label = ctk.CTkLabel(self.voice_frame, text="Select Voice:")
        self.voice_label.grid(row=0, column=0, padx=20, pady=10)
        
        self.voice_combo = ctk.CTkComboBox(self.voice_frame, width=400, values=["Loading..."])
        self.voice_combo.grid(row=0, column=1, padx=10)

        # 3. Speed Slider
        self.speed_label = ctk.CTkLabel(self, text="Speech Speed: 1.0x")
        self.speed_label.pack(pady=(10, 0))
        self.speed_slider = ctk.CTkSlider(self, from_=0.5, to=2.0, command=self.update_speed_label)
        self.speed_slider.set(1.0)
        self.speed_slider.pack(pady=5)

        # 4. Progress Section
        self.progress_label = ctk.CTkLabel(self, text="Ready to generate", font=("Arial", 12))
        self.progress_label.pack(pady=(20, 0))
        
        self.progress_bar = ctk.CTkProgressBar(self, width=500)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10)

        # 5. Buttons
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=20)

        self.save_btn = ctk.CTkButton(self.btn_frame, text="Save as MP3", 
                                      command=self.start_task, fg_color="#28a745", hover_color="#218838")
        self.save_btn.grid(row=0, column=0, padx=10)

        self.status_label = ctk.CTkLabel(self, text="System: Online", text_color="gray")
        self.status_label.pack()

        # Load voices on startup
        threading.Thread(target=self.load_voices, daemon=True).start()

    def update_speed_label(self, _=None):
        self.speed_label.configure(text=f"Speech Speed: {self.speed_slider.get():.1f}x")

    def load_voices(self):
        """Fetches Tamil and English voices from Edge API."""
        async def fetch():
            try:
                manager = await edge_tts.VoicesManager.create()
                # Filter for Tamil (ta) and English (en)
                voices = manager.find(Language="ta") + manager.find(Language="en")
                v_names = sorted([v["ShortName"] for v in voices])
                self.voice_combo.configure(values=v_names)
                
                # Default to Tamil Pallavi if available
                if "ta-IN-PallaviNeural" in v_names:
                    self.voice_combo.set("ta-IN-PallaviNeural")
                else:
                    self.voice_combo.set(v_names[0])
            except Exception as e:
                self.status_label.configure(text=f"Voice Load Error: {e}", text_color="red")

        asyncio.run(fetch())

    def start_task(self):
        """Starts the generation in a background thread to keep UI responsive."""
        self.save_btn.configure(state="disabled")
        self.progress_bar.set(0)
        threading.Thread(target=self.process_audio, daemon=True).start()

    def process_audio(self):
        # 1. CLEAN THE TEXT (Critical for large pastes like the Einstein text)
        raw_text = self.textbox.get("0.0", "end").strip()
        clean_text = raw_text.replace('\n', ' ').replace('\r', '') # Remove line breaks
        clean_text = " ".join(clean_text.split()) # Remove extra spaces/tabs

        if not clean_text:
            self.status_label.configure(text="Error: Text box is empty!", text_color="red")
            self.save_btn.configure(state="normal")
            return

        voice = self.voice_combo.get()
        rate_val = int((self.speed_slider.get() - 1.0) * 100)
        rate_str = f"{rate_val:+d}%"

        self.progress_label.configure(text="Synthesizing Audio...")
        
        async def run_gen():
            try:
                communicate = edge_tts.Communicate(clean_text, voice, rate=rate_str)
                output_file = "generated_audio.mp3"
                
                # Use streaming to update the progress bar visually
                with open(output_file, "wb") as f:
                    async for chunk in communicate.stream():
                        if chunk["type"] == "audio":
                            f.write(chunk["data"])
                            self.progress_bar.step() # Move bar slightly per chunk
                
                return True
            except Exception as e:
                print(f"Error details: {e}")
                return False

        success = asyncio.run(run_gen())

        if success:
            self.progress_bar.set(1.0)
            self.progress_label.configure(text="Generation Complete!")
            self.status_label.configure(text="Success! File saved as 'generated_audio.mp3'", text_color="green")
        else:
            self.status_label.configure(text="Error: Could not connect to API", text_color="red")
        
        self.save_btn.configure(state="normal")

if __name__ == "__main__":
    app = EdgeTTSPro()
    app.mainloop()

