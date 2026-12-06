# Kontent sxemasi

Bu papka API va web birgalikda ishlatadigan JSON Schema shartnomalarini saqlaydi.
Sxemalar JSON Schema Draft 2020-12 formatida.

## Sxemalar

- `schemas/lesson-frontmatter.schema.json` — `lesson.mdx` YAML frontmatter.
- `schemas/scene.schema.json` — `scene.json`; 7 tagacha captionli qadam va
  kamida bitta `predict` boshqaruvi.
- `schemas/quiz.schema.json` — `quiz.yaml`; aynan 3 ta savol.
- `schemas/glossary.schema.json` — `glossary.yaml`; `uz`, `ru`, yoki `en`
  terminlari va bolalarcha hamda rasmiy ta'riflar.

Frontmatter `slug`, `title`, `track`, `module`, `order`, `estimatedMinutes`,
`prerequisites`, va `analogy.name`/`analogy.limit` maydonlarini talab qiladi.
`order` nol dan boshlanadi; dars 5–10 daqiqa davom etadi. `track`, `module`, va
`slug` papka nomlariga mos keladi.

YAML fayllari avval JSON qiymatiga parse qilinadi, keyin mos sxema bilan
tekshiriladi. Barcha darslar `content/` ichidagi bir xil papka tuzilmasidan
foydalanadi. Hozirgi formatda `lesson.mdx` o'zbekcha manba; boshqa tillar uchun
fayl joylashuvi keyingi localization vazifasida belgilanadi.

## Papka tuzilmasi

```text
content/<track>/<module>/<lesson-slug>/
├── lesson.mdx
├── scene.json
├── quiz.yaml
├── practice.py
└── glossary.yaml
```

`lesson.mdx` frontmatter'dan keyin `<Hook>`, `<Scene>`, `<Practice>`, va
`<Recall>` bloklarini shu tartibda saqlaydi. Importer va content-lint keyingi M2
vazifalarida shu sxemalarni ishlatadi.
