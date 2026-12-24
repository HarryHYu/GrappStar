#!/usr/bin/env python3
"""PHONE_TO_FILM.pdf: how ten clips get from a phone into this chat. One page. python3 docs/report/rough_cut/make_phone_to_film.py"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Table
H = os.path.dirname(os.path.abspath(__file__)); B = S("b", fontName="Helvetica", fontSize=11, leading=14.5); HD = S("h", parent=B, fontName="Helvetica-Bold", fontSize=13.5, leading=17, spaceBefore=9, spaceAfter=3); SM = S("s", parent=B, fontSize=9, leading=11.5, spaceBefore=8)
def steps(*x, start=1): return ListFlowable([ListItem(Paragraph(t, B), spaceAfter=3) for t in x], bulletType="1", start=start, leftIndent=20, bulletFontName="Helvetica-Bold")
story = [
    Paragraph("From your phone into the film", S("t", parent=B, fontName="Helvetica-Bold", fontSize=20, leading=25)), Paragraph("You film and send. The cutting is done for you.", B),
    Paragraph("Before you film (once)", HD), steps(
        "iPhone: Settings, Camera, Record Video: <b>1080p at 30</b>, and <b>HDR Video off</b>. Other phones: Full HD, 30. If you forget it, the program repairs it.",
        "Film with the phone lying on its side. For each shot 3 seconds more than the list says, before and after."),
    Paragraph("Send ONE clip first", HD), steps(
        "In this chat tap <b>+</b>, then <b>Photos</b>, and choose one clip. If Photos does not show it: save the clip to Files, then <b>+</b> and <b>Files</b>.",
        "Write its letter under it: <b>D, take 2</b>. You do not have to rename anything.",
        "<b>Keep the app open and the screen on</b> until it is sent. Use wifi.",
        "Wait for the answer. Did it arrive whole? Then send the others.", start=3),
    Paragraph("Send the other nine", HD), steps(
        "<b>One clip in each message, with its letter.</b> Then no two get mixed up.",
        "Only the good take of each shot. A photo is fine for the card with the names.",
        "Last: on the page with your shots tap Copy, and paste the text here.",
        "Keep all clips on your phone until you have seen the finished film.", start=7),
    Paragraph("How big is that?", HD),
    Table([[Paragraph(x, B) for x in r] for r in (("<b>One clip of 30 seconds</b>", "<b>Size, about</b>", "<b>Ten of them</b>"), ("1080p", "35 to 55 MB", "350 to 550 MB"), ("720p, if your wifi is slow", "10 to 14 MB", "100 to 140 MB"))], colWidths=[200, 130, 150], style=[("GRID", (0, 0), (-1, -1), 0.5, "#888888"), ("BACKGROUND", (0, 0), (-1, 0), "#e8eef5"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]),
    Paragraph("If something goes wrong", HD), Paragraph(
        "<b>The chat does not take the film:</b> write that here. Then copy the clips to your computer with the cable or AirDrop. The same program works there.<br/>"
        "<b>It is too big or stops half way:</b> cut the clip shorter in Photos, or film in 720p.<br/>"
        "<b>\"The rest did not arrive\":</b> send that one clip again.<br/>"
        "<b>Do not send clips through a messenger first.</b> Many of them make a film small and blurred, and then the number on the scale is hard to read.<br/>"
        "<b>Look before you send:</b> no face, no name, no school, no street that should not be seen.", B),
    Paragraph("Where the numbers come from: a chat takes up to 500 MB for a file and 20 files (help page of the chat, read 24 December 2026). That page names photos and documents, but it does not name films, "
              "so nobody here knows yet if a film goes through: that is why you send one first. Sizes: calculated from the phone maker's page, 70 to 105 MB a minute in 1080p and 19 to 27 MB in 720p, written there for exported films. "
              "On the way a phone may turn the film into another format or make it smaller. Reports about that differ, and we have not tried it. Compare the size on your phone with the size that arrived.", SM)]
SimpleDocTemplate(H + "/PHONE_TO_FILM.pdf", pagesize=A4, leftMargin=52, rightMargin=52, topMargin=36, bottomMargin=30, title="From your phone into the film", invariant=1).build(story)
