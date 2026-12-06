# Content

Dars kontenti shu yerda saqlanadi (kod sifatida).

Tuzilma:

```text
content/
  <track>/
    <module>/
      <lesson>/
        lesson.mdx
        scene.json
        quiz.yaml
        practice.py
        glossary.yaml
```

Har dars `Savol → Ko'r → Qil → Esla` formatiga amal qiladi.
`practice.py` boshlang'ich kod va tekshiruvlarni, `glossary.yaml` esa dars terminlarini saqlaydi.
`lesson.mdx` frontmatter maydonlari va JSON/YAML fayllari uchun umumiy shartnomalar
`packages/content-schema/schemas/` ichida. Hozircha `lesson.mdx` o'zbekcha manba;
tarjima fayllarining joylashuvi keyingi localization vazifasida belgilanadi.
