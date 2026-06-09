import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

BASE_DIR = Path(__file__).resolve().parent


class VoiceCloningApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Voice Cloning Project")
        self.root.geometry("820x520")
        self.build_menu()
        self.build_body()

    def build_menu(self) -> None:
        menu_bar = tk.Menu(self.root)
        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label="Exit", command=self.root.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menu_bar, tearoff=False)
        help_menu.add_command(label="About", command=self.show_about)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menu_bar)

    def build_body(self) -> None:
        main_frame = tk.Frame(self.root, padx=12, pady=12)
        main_frame.pack(fill=tk.BOTH, expand=True)

        header = tk.Label(main_frame, text="Voice Cloning Project", font=("Segoe UI", 18, "bold"))
        header.pack(anchor="w", pady=(0, 10))

        source_frame = tk.Frame(main_frame)
        source_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(source_frame, text="Source audio (.mp3/.wav):", width=20, anchor="w").pack(side=tk.LEFT)
        self.source_audio_var = tk.StringVar()
        tk.Entry(source_frame, textvariable=self.source_audio_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 4))
        tk.Button(source_frame, text="Browse", command=self.select_source_audio, width=10).pack(side=tk.RIGHT)

        text_label = tk.Label(main_frame, text="Text to synthesize:", anchor="w")
        text_label.pack(fill=tk.X)

        self.voice_text = scrolledtext.ScrolledText(main_frame, height=8, wrap=tk.WORD)
        self.voice_text.pack(fill=tk.BOTH, expand=False, pady=(4, 10))

        output_frame = tk.Frame(main_frame)
        output_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(output_frame, text="Output file:", width=20, anchor="w").pack(side=tk.LEFT)
        self.output_path_var = tk.StringVar(value=str(BASE_DIR / "voice_clone_output.wav"))
        tk.Entry(output_frame, textvariable=self.output_path_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 4))
        tk.Button(output_frame, text="Browse", command=self.select_output_file, width=10).pack(side=tk.RIGHT)

        tk.Button(main_frame, text="Run voice clone", command=self.clone_voice, width=20).pack(pady=(0, 10))

        clone_help = tk.Label(main_frame, text="Choose source audio and text, then click Run voice clone.", anchor="w", fg="#333333")
        clone_help.pack(fill=tk.X)

        self.status_text = scrolledtext.ScrolledText(main_frame, height=10, wrap=tk.WORD, state="disabled")
        self.status_text.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.append_status("Ready to clone voice from mp3 + text.")

    def show_about(self) -> None:
        messagebox.showinfo(
            "About",
            "Voice Cloning Project\n\nSelect a source audio file and a text prompt, then click Run voice clone.\nIf the required voice cloning dependencies are installed, the engine will run.",
        )

    def append_status(self, message: str) -> None:
        self.status_text.configure(state="normal")
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.configure(state="disabled")

    def select_source_audio(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select source audio sample",
            initialdir=BASE_DIR,
            filetypes=[("Audio files", "*.wav;*.mp3;*.flac;*.ogg"), ("All files", "*")],
        )
        if selected:
            self.source_audio_var.set(selected)

    def select_output_file(self) -> None:
        selected = filedialog.asksaveasfilename(
            title="Choose output file",
            initialdir=BASE_DIR,
            defaultextension=".wav",
            filetypes=[("Wave files", "*.wav"), ("All files", "*")],
        )
        if selected:
            self.output_path_var.set(selected)

    def clone_voice(self) -> None:
        source = self.source_audio_var.get().strip()
        output = self.output_path_var.get().strip()
        text = self.voice_text.get("1.0", tk.END).strip()

        if not source or not Path(source).exists():
            messagebox.showwarning("Invalid source", "Select a valid source audio file.")
            return
        if not output:
            messagebox.showwarning("Invalid output", "Select a valid output file path.")
            return
        if not text:
            messagebox.showwarning("Missing text", "Enter the text to synthesize.")
            return

        self.append_status(f"Source audio: {source}")
        self.append_status(f"Text to clone: {text}")
        self.append_status("Analyzing voice characteristics...")

        try:
            from openvoice import se_extractor  # type: ignore
            from openvoice.api import ToneColorConverter  # type: ignore
            import melo  # type: ignore

            self.append_status("Loading voice analysis engine...")
            
            # Extract speaker embeddings from source audio
            self.append_status("Extracting speaker embeddings from source audio...")
            speaker_embeddings = se_extractor.get_se(source)
            self.append_status(f"Speaker embeddings extracted: {speaker_embeddings.shape if hasattr(speaker_embeddings, 'shape') else 'ready'}")

            # Initialize TTS and voice converter
            self.append_status("Initializing TTS and voice converter...")
            device = "cuda:0"  # Use GPU if available
            tone_color_converter = ToneColorConverter(
                "checkpoints/converter",
                device=device
            )

            # Generate speech from text using MeloTTS
            self.append_status("Generating speech from text...")
            mel_model = melo.TTS(language="EN", device=device)
            mel_model.tts_to_file(text, speaker="EN-US", output_path="temp_tts.wav")
            self.append_status("Speech generated from text.")

            # Clone voice by converting tone/timbre
            self.append_status("Applying voice characteristics to synthesized speech...")
            tone_color_converter.convert(
                audio_src="temp_tts.wav",
                src_se=speaker_embeddings,
                tgt_se=speaker_embeddings,
                output_path=output,
                message="Please wait..."
            )

            self.append_status(f"Voice cloning complete! Output saved to: {output}")
            messagebox.showinfo("Success", f"Voice cloning completed!\nOutput: {output}")

        except ImportError as exc:
            self.append_status(f"Dependency error: {exc}")
            self.append_status("MeloTTS or OpenVoice not installed.")
            messagebox.showerror(
                "Dependencies missing",
                f"Voice cloning packages not found: {exc}\n\nInstall requirements using:\n& .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt",
            )
        except Exception as exc:
            self.append_status(f"Error during voice cloning: {exc}")
            messagebox.showerror("Error", f"Voice cloning failed:\n{exc}")

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceCloningApp(root)
    root.mainloop()
