# Programs can make files! This one saves a note and reads it back.
# The note.txt file appears in the same folder as your program.
with open("note.txt", "w", encoding="utf-8") as f:
    f.write("Remember to feed the turtle!\n")

with open("note.txt", encoding="utf-8") as f:
    print("The note says:", f.read())
