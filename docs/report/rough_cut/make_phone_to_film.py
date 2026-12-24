#!/usr/bin/env python3
"""PHONE_TO_FILM.pdf: how ten clips get from a phone into this chat. One page. python3 docs/report/rough_cut/make_phone_to_film.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Table
import phone_space as PS
H = os.path.dirname(os.path.abspath(__file__)); B = S("b", fontName="Helvetica", fontSize=9.2, leading=11.4); HD = S("h", parent=B, fontName="Helvetica-Bold", fontSize=13.5, leading=17, spaceBefore=7, spaceAfter=2); SM = S("s", parent=B, fontSize=8.5, leading=10.5, spaceBefore=6)
def steps(*x, start=1): return ListFlowable([ListItem(Paragraph(t, B), spaceAfter=3) for t in x], bulletType="1", start=start, leftIndent=20, bulletFontName="Helvetica-Bold")
story = [
    Paragraph("From your phone into the film", S("t", parent=B, fontName="Helvetica-Bold", fontSize=20, leading=25)), Paragraph("You film and send. The cutting is done for you.", B),
    Paragraph("Before you film (once)", HD), steps(
        "iPhone: Settings, Camera, Record Video: <b>1080p at 30</b>, and <b>HDR Video off</b>. Other phones: in the camera app, video size Full HD, 30. <b>Not 4K.</b>",
        f"<b>{PS.FREE} GB free</b> before a garden or sand morning (Settings, General, iPhone Storage). {PS.PULLS} films of {PS.MINUTES[0]} to {PS.MINUTES[1]} minutes are {PS.words('1080p')} GB, in 4K {PS.words('4K')} GB. Full in the middle? Delete nothing: the other phone films. No other phone: stop after this round.",
        "Phone lying on its side. Start 3 seconds before the action, stop 3 seconds after it. <b>You have filmed already? Send it as it is.</b> Do not film again because of this page."),
    Paragraph("Every evening, before you sleep", HD), Paragraph(
        "<b>1. The numbers as text into the chat.</b> <b>2. All films of today by cable or AirDrop into a folder on the computer,</b> its name is the date. As many there as on the phone, and the last one opens? <b>Delete nothing on the phone before the Sunday copy</b> to a second place. Too full? That copy tonight. "
        "Photos with iCloud is no second copy: what you delete on the phone goes there too.", B),
    Paragraph("Look at each clip before you send it", HD), steps(
        "<b>A face, a name, a school or a street that should not be seen? Do not send it.</b> Cut that part off, or film again. Only the card with the names (shot N) shows names, and you decide which.",
        "Three takes of one shot? Send only the best one: sharp, the number on the scale can be read, nobody talks into it.", start=4),
    Paragraph("Send ONE clip first", HD), steps(
        "In this chat tap <b>+</b> (or the paper clip), then <b>Photos</b>, and choose one clip. You can not choose it? In Photos: Share, Save to Files. Then <b>+</b> and <b>Files</b>.",
        "<b>In the same message, before you send:</b> write its letter from your shot list, for example <b>D</b>. You do not know the letter? Write what one sees in the clip. No need to rename anything.",
        "<b>Keep the app open and touch the screen now and then,</b> so that it does not go dark. Use wifi.",
        "<b>Wait for the answer</b> that the clip arrived whole, with its length in seconds. No such answer: do not send more, ask.", start=6),
    Paragraph("Send the others", HD), steps(
        "<b>One clip in each message, with its letter.</b>",
        "You used the page with the shots on your phone (shots.html)? Tap Copy there and paste the text here. If not, leave this out.",
        "Keep all clips on your phone until you have seen the finished film. No room left? Take away only films that open on the computer and on the second place.", start=10),
    Paragraph("How big is that?", HD),
    Table([[Paragraph(x, B) for x in r] for r in (("<b>One clip</b>", "<b>Size, about</b>", "<b>Ten of them</b>"), ("1080p, 30 seconds long", "35 to 55 MB", "350 to 550 MB"), ("1080p, 2 minutes long", "140 to 210 MB", "too much: cut a shorter copy"), ("720p, 30 seconds, if your wifi is slow", "10 to 14 MB", "100 to 140 MB"))], colWidths=[200, 130, 150], style=[("GRID", (0, 0), (-1, -1), 0.5, "#888888"), ("BACKGROUND", (0, 0), (-1, 0), "#e8eef5"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]),
    Paragraph("If something goes wrong", HD), Paragraph(
        "<b>It stops half way, or \"the rest did not arrive\":</b> send the same clip once more. Stops again? Make a shorter <b>copy</b> (in Photos: Edit, cut, Save as New Clip) and keep the original.<br/>"
        "<b>The chat does not take films at all:</b> write that here. With a computer: copy the clips over with the cable or AirDrop, the same program works there. No computer: write that too, then we look for another way.<br/>"
        "<b>\"Too many files\":</b> write here which letters are still missing. Do not begin a new chat, the clips would lie apart.<br/>"
        "<b>Not through a messenger first.</b> Many make a film small and blurred, and then the number on the scale is hard to read.", B),
    Paragraph("Where the numbers come from: a chat takes up to 500 MB for a file and 20 files (help page of the chat, read 24 December 2026). That page names photos and documents, but it does not name films, "
              "so nobody here knows yet if a film goes through: that is why you send one first. Sizes: calculated from the phone maker's page, 70 to 105 MB a minute in 1080p and 19 to 27 MB in 720p, written there for exported films. "
              "Free room: iMore's numbers for 1080p and 4K, 60 to 130 and 170 to 350 MB a minute, times 18 films (phone_space.py). iCloud: help page 108782. On the way a phone may turn the film into another format or make it smaller. Reports about that differ, and we have not tried it. Compare the size on your phone with the size that arrived.", SM)]
SimpleDocTemplate(H + "/PHONE_TO_FILM.pdf", pagesize=A4, leftMargin=52, rightMargin=52, topMargin=30, bottomMargin=26, title="From your phone into the film", invariant=1).build(story)
