import pygame
import tkinter as tkr
from tkinter.filedialog import askdirectory
import os

musicplayer = tkr.Tk()

musicplayer.title("Music Player")

musicplayer.geometry("450x350")

directory = askdirectory();

os.chdir(directory)

sounglist = os.listdir()

playlist = tkr.Listbox(musicplayer, font="Cambria 14 bold", bg="cyan2", selectmode=tkr.SINGLE)

for item in sounglist:
    pos = 0
    playlist.insert(pos, item)
    pos = pos + 1


def play():
    pygame.mixer.music.load(playlist.get(tkr.ACTIVE))
    var.set(playlist.get(tkr.ACTIVE))
    pygame.mixer.music.play()


def ExitMusicPlayer():
    pygame.mixer.music.stop()


def pause():
    pygame.mixer.music.pause()


def resume():
    pygame.mixer.music.unpause()


Button_play = tkr.Button(musicplayer, width=5, height=3, font="Cambria 14 bold", text="Play Music", command=play, bg="lime green", fg="black")
Button_stop = tkr.Button(musicplayer, width=5, height=3, font="Cambria 14 bold", text="Stop Music", command=ExitMusicPlayer, bg="red", fg="black")
Button_pause = tkr.Button(musicplayer, width=5, height=3, font="Cambria 14 bold", text="Pause Music", command=pause, bg="yellow", fg="black")
Button_resume = tkr.Button(musicplayer, width=5, height=3, font="Cambria 14 bold", text="Resume Music", command=resume, bg="yellow", fg="black")

Button_play.pack(fill="x")
Button_stop.pack(fill="x")
Button_pause.pack(fill="x")
Button_resume.pack(fill="x")

playlist.pack(fill="both", expand="yes")

var = tkr.StringVar()
songtitle = tkr.Label(musicplayer, font="Cambria 12 bold", textvariable=var)
songtitle.pack()

pygame.init()
pygame.mixer.init()

musicplayer.mainloop()

