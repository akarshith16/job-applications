// Akarshith Reddy - reusable cover letter layout for Typst
// Matches the look of the existing Cover Letter.docx

#let rulecolor = rgb("#1F497D")
#let contactcolor = rgb("#333333")
#let bodycolor = rgb("#2b2b2b")

// doc(body): wraps ALL layout settings
#let doc(body) = {
  set page(
    paper: "a4",
    margin: (top: 20mm, bottom: 18mm, left: 23mm, right: 23mm),
    footer: none,
  )
  set text(font: "Calibri", size: 11pt, fill: bodycolor)
  set par(leading: 1.32em, spacing: 6pt)
  body
}

// ---- Letter head: name + blue rule ----
#let letterhead(name) = [
  #set text(size: 19pt, weight: "bold")
  #smallcaps(name)
  #v(1.5mm)
  #line(length: 100%, stroke: 1pt + rulecolor)
  #v(5mm)
]

// ---- Contact line ----
#let contactline(contact) = [
  #set text(size: 9.5pt, fill: contactcolor)
  #contact
  #v(6mm)
]

// ---- Date ----
#let letterdate(date) = [
  #date
  #v(6mm)
]

// ---- Recipient block ----
#let recipient(company, location) = [
  #text(weight: "bold")[#company]
  #location
  #v(6mm)
]

// ---- Salutation ----
#let salutation(txt) = [
  #set par(spacing: 0pt)
  #txt
  #v(3mm)
]

// ---- Closing + signature ----
#let closing(name, city) = [
  #v(6mm)
  #text[Regards,]
  #v(8mm)
  #text(weight: "bold")[#name]
  #v(2mm)
  #text(size: 9.5pt, fill: contactcolor)[#city]
]
