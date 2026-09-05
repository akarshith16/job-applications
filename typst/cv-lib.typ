// Akarshith Reddy - reusable CV layout for Typst
// Matches the look of Akarshith Reddy - CV(2).pdf / CV.docx
// blue = #1F497D (section rules)

#let rulecolor = rgb("#1F497D")
#let contactcolor = rgb("#333333")

// doc(body): wraps ALL layout settings and renders the body inside them
#let doc(body) = {
  set page(
    paper: "us-letter",
    margin: (top: 9mm, bottom: 9mm, left: 13mm, right: 13mm),
    footer: none,
  )
  set text(
    font: "Calibri",
    size: 10.2pt,
    fill: rgb("#2b2b2b"),
  )
  set par(leading: 1.17em, spacing: 0em)
  body
}

// ---- Name header ----
#let namesection(name, contact) = [
  #set text(size: 22pt, weight: "bold")
  #smallcaps(name)
  #v(1mm)
  #set text(size: 9.2pt, fill: contactcolor)
  #link("mailto:akarshith@student.ie.edu")[#contact]
  #v(2.5mm)
  #line(length: 100%, stroke: 0.9pt + rulecolor)
  #v(0.5mm)
]

// ---- Section heading with blue bottom rule ----
#let cvsection(title) = {
  v(2mm)
  text(size: 10.4pt, weight: "bold", fill: rulecolor)[#smallcaps(title)]
  v(0.8mm)
  line(length: 100%, stroke: 0.5pt + rulecolor)
  v(1mm)
}

// ---- Org/school line with right-aligned location ----
#let orgline(org, loc) = {
  v(1.4mm)
  grid(
    columns: (1fr, auto),
    align(horizon)[#text(weight: "bold")[#smallcaps(org)]],
    align(horizon)[#text(weight: "bold")[#smallcaps(loc)]],
  )
  v(0.5mm)
}

// ---- Role/degree line with right-aligned dates ----
#let roleline(role, dates) = {
  grid(
    columns: (1fr, auto),
    align(horizon)[#text(style: "italic")[#role]],
    align(horizon)[#text(style: "italic")[#dates]],
  )
  v(0.5mm)
}

// ---- Bullet list with hanging indent ----
#let cvbullets(body) = {
  set list(indent: 3.5mm, body-indent: 5mm, spacing: 0.7mm, marker: [•])
  body
}
