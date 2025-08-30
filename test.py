import win32com.client

# Start Word application
word = win32com.client.Dispatch("Word.Application")
word.Visible = True

# Open your resume
doc = word.Documents.Open(r"C:\\Users\\tbhas\\Desktop\\Test_Resume.docx")  # <-- Your file path

find_text = "PROFESSIONAL SUMMARY:"
replace_text = "10+ years of end-to-end AI/ML delivery across cloud, NLP, and analytics platforms."+"\n"

for idx, para in enumerate(doc.Paragraphs):
    if para.Range.Text.strip().startswith(find_text):
        summary_idx = idx
        break
else:
    print("Heading not found!")
    doc.Close(False)
    word.Quit()
    exit()

# Delete the next two paragraphs after the heading


# Insert your bullet in the next (now 3rd) paragraph

with open("updated_professional_summary.txt", "r", encoding="utf-8") as f:
    for line in f:
        index=line.strip()
        index=index[1:]


        target_para = doc.Paragraphs[summary_idx + 1]
        target_para.Range.Text = index+ '\n'
        summary_idx=summary_idx+1

    # doc.Paragraphs[summary_idx + 1].Range.Delete()


find_text = "PROFESSIONAL EXPERIENCE:"
replace_text = "."+"\n"

for idx, para in enumerate(doc.Paragraphs):
    if para.Range.Text.strip().startswith(find_text):
        summary_idx = idx
        break
else:
    print("Heading not found!")
    doc.Close(False)
    word.Quit()
    exit()

print(summary_idx)
summary_idx=summary_idx+5
with open("updated_latest_experience.txt", "r", encoding="utf-8") as f:
    i=0
    for line in f:
        if i==5:
            break
        index=line.strip()
        # index=index[:]
        target_para = doc.Paragraphs[summary_idx]
        summary_idx=summary_idx+1
        target_para.Range.Text = index+ '\r'
        summary_idx=summary_idx+1
        i=i+1
    

    doc.Paragraphs[summary_idx + 1].Range.Delete()


# # target_para.Range.ListFormat.ApplyBulletDefault()

# Save changes
doc.SaveAs(r"C:\\Users\\tbhas\\Desktop\\YourResume_Updated.docx")
# doc.Close()
# word.Quit()
print("✅ Removed two paragraphs and inserted bullet at the new position!")
