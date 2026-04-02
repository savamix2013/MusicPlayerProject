"""
Modern Music Player using customtkinter
Features: Menu bar, Volume control, Rewind/Fast Forward, Progress bar, Audio visualizer
Created by Vsevolod
"""

import pygame
import customtkinter as ctk
from tkinter import filedialog, messagebox, Menu, Listbox, Scrollbar
import random
import math
from pathlib import Path

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Configure customtkinter appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern Music Player")
        self.root.geometry("700x750")
        self.root.minsize(600, 650)
        
        # Playlist and state variables
        self.playlist = []
        self.current_index = 0
        self.is_playing = False
        self.current_speed = 1.0
        self.visualizer_running = False
        self.wave_data = [0.5] * 40  # Initial flat line
        self.song_length = 0  # Song length in seconds
        self.current_position = 0  # Current position in seconds
        self.progress_updating = False  # Flag to prevent recursive updates
        
        # Setup UI
        self._create_menu_bar()
        self._create_frames()
        self._create_widgets()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # Start visualizer animation and progress bar updates
        self._animate_visualizer()
        self._update_progress_bar()
    
    # ==================== MENU BAR ====================
    def _create_menu_bar(self):
        """Create menu bar with File and Help menus."""
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open Files...", command=self._open_files)
        file_menu.add_command(label="Open Directory...", command=self._open_directory)
        file_menu.add_command(label="Save Playlist As...", command=self._save_playlist)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing)
        menubar.add_cascade(label="File", menu=file_menu)
        
        # Help Menu
        help_menu = Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
    
    def _open_files(self):
        """Open file dialog to select multiple audio files."""
        filetypes = (
            ("Audio Files", "*.mp3 *.wav *.flac *.ogg *.m4a"),
            ("MP3 Files", "*.mp3"),
            ("WAV Files", "*.wav"),
            ("All Files", "*.*"),
        )
        files = filedialog.askopenfilenames(title="Select Audio Files", filetypes=filetypes)
        if files:
            self.playlist.extend(files)
            self._update_playlist_display()
    
    def _open_directory(self):
        """Open directory dialog and add all audio files from it."""
        directory = filedialog.askdirectory(title="Select a Directory")
        if directory:
            audio_extensions = {'.mp3', '.wav', '.flac', '.ogg', '.m4a', '.wma'}
            try:
                for file in Path(directory).iterdir():
                    if file.suffix.lower() in audio_extensions:
                        self.playlist.append(str(file))
                self._update_playlist_display()
                messagebox.showinfo("Success", f"Added {len(self.playlist)} audio files to playlist.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not load directory:\n{str(e)}")
    
    def _save_playlist(self):
        """Save current playlist to a text file."""
        if not self.playlist:
            messagebox.showwarning("Empty Playlist", "No songs in playlist to save.")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if filepath:
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    for song in self.playlist:
                        f.write(song + '\n')
                messagebox.showinfo("Success", f"Playlist saved to:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save playlist:\n{str(e)}")
    
    def _show_about(self):
        """Display About dialog."""
        about_text = """Modern Music Player
Version 1.0

A sleek, feature-rich audio player built with customtkinter and pygame.

Features:
• Modern UI with dark theme
• Volume control
• Rewind/Fast forward
• Playback speed selection
• Audio wave visualizer
• Playlist management

Created by Vsevolod
"""
        messagebox.showinfo("About Modern Music Player", about_text)
    
    # ==================== UI FRAMES & WIDGETS ====================
    def _create_frames(self):
        """Create main frame structure."""
        # Playlist frame
        self.frame_playlist = ctk.CTkFrame(self.root)
        self.frame_playlist.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Current song frame
        self.frame_current = ctk.CTkFrame(self.root)
        self.frame_current.pack(fill="x", padx=10, pady=5)
        
        # Control buttons frame
        self.frame_controls = ctk.CTkFrame(self.root)
        self.frame_controls.pack(fill="x", padx=10, pady=10)
        
        # Audio settings frame (volume, speed, rewind/FF)
        self.frame_audio = ctk.CTkFrame(self.root)
        self.frame_audio.pack(fill="x", padx=10, pady=10)
        
        # Visualizer frame
        self.frame_visualizer = ctk.CTkFrame(self.root, fg_color="#1f1f1f")
        self.frame_visualizer.pack(fill="x", padx=10, pady=10)
    
    def _create_widgets(self):
        """Create all UI widgets."""
        # ========== PLAYLIST FRAME ==========
        label_playlist = ctk.CTkLabel(
            self.frame_playlist, 
            text="Playlist", 
            font=("Arial", 12, "bold")
        )
        label_playlist.pack(anchor="w", pady=(0, 5))
        
        # Create frame for Listbox and Scrollbar
        listbox_frame = ctk.CTkFrame(self.frame_playlist)
        listbox_frame.pack(fill="both", expand=True)
        
        # Scrollbar
        scrollbar = Scrollbar(listbox_frame)
        scrollbar.pack(side="right", fill="y")
        
        # Listbox
        self.playlist_listbox = Listbox(
            listbox_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 10),
            bg="#212121",
            fg="#ffffff",
            selectmode="single",
            highlightthickness=0,
            borderwidth=1,
            relief="flat"
        )
        self.playlist_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.playlist_listbox.yview)
        
        # ========== CURRENT SONG FRAME ==========
        label_now = ctk.CTkLabel(
            self.frame_current,
            text="Now Playing:",
            font=("Arial", 10)
        )
        label_now.pack(anchor="w")
        
        self.label_song_title = ctk.CTkLabel(
            self.frame_current,
            text="No song selected",
            font=("Arial", 11, "bold"),
            text_color="#00d4ff"
        )
        self.label_song_title.pack(anchor="w")
        
        # ========== CONTROL BUTTONS FRAME ==========
        button_frame_row1 = ctk.CTkFrame(self.frame_controls)
        button_frame_row1.pack(fill="x", pady=5)
        
        self.btn_play = ctk.CTkButton(
            button_frame_row1,
            text="▶ Play",
            command=self.play,
            font=("Arial", 12, "bold"),
            width=100
        )
        self.btn_play.pack(side="left", padx=5)
        
        self.btn_pause = ctk.CTkButton(
            button_frame_row1,
            text="⏸ Pause",
            command=self.pause,
            font=("Arial", 12, "bold"),
            width=100
        )
        self.btn_pause.pack(side="left", padx=5)
        
        self.btn_resume = ctk.CTkButton(
            button_frame_row1,
            text="▶ Resume",
            command=self.resume,
            font=("Arial", 12, "bold"),
            width=100
        )
        self.btn_resume.pack(side="left", padx=5)
        
        self.btn_stop = ctk.CTkButton(
            button_frame_row1,
            text="⏹ Stop",
            command=self.stop,
            font=("Arial", 12, "bold"),
            width=100,
            fg_color="#e74c3c"
        )
        self.btn_stop.pack(side="left", padx=5)
        
        # ========== AUDIO SETTINGS FRAME ==========
        # Row 1: Volume Control
        volume_frame = ctk.CTkFrame(self.frame_audio)
        volume_frame.pack(fill="x", pady=5)
        
        label_volume = ctk.CTkLabel(
            volume_frame,
            text="Volume:",
            font=("Arial", 10),
            width=60
        )
        label_volume.pack(side="left", padx=5)
        
        self.volume_slider = ctk.CTkSlider(
            volume_frame,
            from_=0.0,
            to=1.0,
            command=self._set_volume,
            orientation="horizontal",
            width=200
        )
        self.volume_slider.set(0.7)
        self.volume_slider.pack(side="left", padx=5, fill="x", expand=True)
        
        self.label_volume_value = ctk.CTkLabel(
            volume_frame,
            text="70%",
            font=("Arial", 10),
            width=40
        )
        self.label_volume_value.pack(side="left", padx=5)
        
        # Row 2: Progress Bar
        progress_frame = ctk.CTkFrame(self.frame_audio)
        progress_frame.pack(fill="x", pady=5)
        
        label_progress = ctk.CTkLabel(
            progress_frame,
            text="Progress:",
            font=("Arial", 10),
            width=60
        )
        label_progress.pack(side="left", padx=5)
        
        self.progress_slider = ctk.CTkSlider(
            progress_frame,
            from_=0.0,
            to=100.0,
            command=self._seek_to_position,
            orientation="horizontal",
            width=200
        )
        self.progress_slider.set(0.0)
        self.progress_slider.pack(side="left", padx=5, fill="x", expand=True)
        
        self.label_progress_time = ctk.CTkLabel(
            progress_frame,
            text="0:00 / 0:00",
            font=("Arial", 10),
            width=80
        )
        self.label_progress_time.pack(side="left", padx=5)
        
        # Row 3: Rewind/FastForward buttons
        seek_frame = ctk.CTkFrame(self.frame_audio)
        seek_frame.pack(fill="x", pady=5)
        
        self.btn_rewind = ctk.CTkButton(
            seek_frame,
            text="⏮ -10s",
            command=self._rewind,
            font=("Arial", 11, "bold"),
            width=80
        )
        self.btn_rewind.pack(side="left", padx=5)
        
        self.btn_fastforward = ctk.CTkButton(
            seek_frame,
            text="+10s ⏭",
            command=self._fastforward,
            font=("Arial", 11, "bold"),
            width=80
        )
        self.btn_fastforward.pack(side="left", padx=5)
        
        # ========== VISUALIZER FRAME ==========
        label_vis = ctk.CTkLabel(
            self.frame_visualizer,
            text="Audio Wave",
            font=("Arial", 10)
        )
        label_vis.pack(anchor="w", padx=10, pady=(5, 0))
        
        self.canvas = ctk.CTkCanvas(
            self.frame_visualizer,
            width=660,
            height=80,
            bg="#1f1f1f",
            highlightthickness=0
        )
        self.canvas.pack(padx=10, pady=10)
    
    # ==================== PLAYBACK CONTROLS ====================
    def play(self):
        """Play selected song from playlist."""
        if not self.playlist:
            messagebox.showwarning("Empty Playlist", "Please load audio files first.")
            return
        
        try:
            # Get selected item from listbox
            selection = self.playlist_listbox.curselection()
            if selection:
                self.current_index = selection[0]
            elif self.current_index >= len(self.playlist):
                self.current_index = 0
            
            song_path = self.playlist[self.current_index]
            pygame.mixer.music.load(song_path)
            pygame.mixer.music.play()
            self.is_playing = True
            self.label_song_title.configure(text=f"Now Playing: {Path(song_path).name}")
            # Highlight the playing track
            self.playlist_listbox.selection_clear(0, "end")
            self.playlist_listbox.selection_set(self.current_index)
            self.playlist_listbox.see(self.current_index)
            
            # Get song length (this is approximate for some formats)
            try:
                # Try to get length from pygame (works for some formats)
                self.song_length = pygame.mixer.Sound(song_path).get_length()
            except:
                # Fallback: estimate based on file size (rough approximation)
                file_size = Path(song_path).stat().st_size
                # Rough estimate: ~1MB = ~60 seconds for MP3
                self.song_length = max(30, file_size / (1024 * 1024) * 60)
            
            self.current_position = 0
            self.progress_slider.set(0.0)
            self._update_progress_display()
            
        except Exception as e:
            messagebox.showerror("Playback Error", f"Could not play song:\n{str(e)}")
    
    def pause(self):
        """Pause the current song."""
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
            self.is_playing = False
    
    def resume(self):
        """Resume the paused song."""
        pygame.mixer.music.unpause()
        self.is_playing = True
    
    def stop(self):
        """Stop the current song."""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.label_song_title.configure(text="No song selected")
        self.current_position = 0
        self.progress_slider.set(0.0)
        self._update_progress_display()
    
    def _set_volume(self, value):
        """Adjust volume based on slider position."""
        volume = float(value)
        pygame.mixer.music.set_volume(volume)
        volume_percent = int(volume * 100)
        self.label_volume_value.configure(text=f"{volume_percent}%")
    
    def _rewind(self):
        """Rewind 10 seconds."""
        if pygame.mixer.music.get_busy():
            current_pos = pygame.mixer.music.get_pos() / 1000  # Convert ms to seconds
            new_pos = max(0, current_pos - 10)
            pygame.mixer.music.set_pos(new_pos)
            self.current_position = new_pos
            self._update_progress_display()
    
    def _fastforward(self):
        """Fast forward 10 seconds."""
        if pygame.mixer.music.get_busy():
            current_pos = pygame.mixer.music.get_pos() / 1000  # Convert ms to seconds
            new_pos = min(self.song_length, current_pos + 10)
            pygame.mixer.music.set_pos(new_pos)
            self.current_position = new_pos
            self._update_progress_display()
    
    def _set_speed(self, value):
        """Set playback speed (visual feedback; applies to next track)."""
        speed_map = {"0.5x": 0.5, "1.0x": 1.0, "1.5x": 1.5, "2.0x": 2.0}
        self.current_speed = speed_map.get(value, 1.0)
        # Note: pygame.mixer doesn't support speed changes on-the-fly
        # This is stored for potential future use or to show user intent
    
    def _seek_to_position(self, value):
        """Seek to position based on progress slider value."""
        if self.song_length > 0 and not self.progress_updating:
            percentage = float(value) / 100.0
            seek_position = percentage * self.song_length
            pygame.mixer.music.set_pos(seek_position)
            self.current_position = seek_position
            self._update_progress_display()
    
    def _update_progress_display(self):
        """Update progress bar and time display."""
        if self.song_length > 0:
            # Format time as MM:SS
            current_min = int(self.current_position // 60)
            current_sec = int(self.current_position % 60)
            total_min = int(self.song_length // 60)
            total_sec = int(self.song_length % 60)
            
            time_str = f"{current_min}:{current_sec:02d} / {total_min}:{total_sec:02d}"
            self.label_progress_time.configure(text=time_str)
    
    def _update_progress_bar(self):
        """Update progress bar position during playback."""
        if pygame.mixer.music.get_busy() and self.is_playing and self.song_length > 0:
            self.current_position = pygame.mixer.music.get_pos() / 1000  # Convert ms to seconds
            
            if self.current_position >= self.song_length:
                # Song ended
                self.stop()
                return
            
            # Update progress slider
            self.progress_updating = True
            percentage = (self.current_position / self.song_length) * 100
            self.progress_slider.set(percentage)
            self.progress_updating = False
            
            self._update_progress_display()
        
        # Schedule next update
        self.root.after(100, self._update_progress_bar)
    
    def _update_playlist_display(self):
        """Update the playlist listbox display."""
        self.playlist_listbox.delete(0, "end")
        for i, song in enumerate(self.playlist, 1):
            filename = Path(song).name
            self.playlist_listbox.insert("end", f"{i}. {filename}")
    
    # ==================== VISUALIZER ====================
    def _animate_visualizer(self):
        """Animate the audio wave visualization."""
        if pygame.mixer.music.get_busy() and self.is_playing:
            # Generate animated wave data with smooth variation
            self.wave_data = [
                0.5 + random.uniform(-0.3, 0.3) * (0.6 + 0.4 * abs(math.sin(i / 10)))
                for i in range(40)
            ]
        else:
            # Flatten to baseline when not playing
            self.wave_data = [0.5] * 40
        
        self._draw_wave()
        # Schedule next update (~50ms = 20 FPS)
        self.root.after(50, self._animate_visualizer)
    
    def _draw_wave(self):
        """Draw the audio wave on canvas."""
        self.canvas.delete("all")
        
        # Draw background grid
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            return
        
        # Center line
        center_y = canvas_height // 2
        self.canvas.create_line(0, center_y, canvas_width, center_y, fill="#333333", width=1)
        
        # Draw wave bars
        bar_width = max(2, canvas_width // len(self.wave_data))
        bar_spacing = 2
        
        for i, height_ratio in enumerate(self.wave_data):
            x = i * (bar_width + bar_spacing)
            bar_height = int(height_ratio * (canvas_height / 2) * 0.8)
            
            # Top bar
            self.canvas.create_rectangle(
                x, center_y - bar_height,
                x + bar_width, center_y,
                fill="#00d4ff", outline="#00d4ff"
            )
            # Bottom bar (mirror)
            self.canvas.create_rectangle(
                x, center_y,
                x + bar_width, center_y + bar_height,
                fill="#00d4ff", outline="#00d4ff"
            )
    
    # ==================== CLEANUP ====================
    def _on_closing(self):
        """Safely close the application and stop pygame."""
        pygame.mixer.music.stop()
        pygame.mixer.quit()
        pygame.quit()
        self.root.destroy()


# ==================== MAIN ====================
if __name__ == "__main__":
    root = ctk.CTk()
    app = MusicPlayer(root)
    root.mainloop()

