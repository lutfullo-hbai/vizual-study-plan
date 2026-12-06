# Content

Dars kontenti shu yerda saqlanadi (kod sifatida).

Tuzilma:

```text
content/
  <track>/
    track.yaml
    <module>/
      module.yaml
      <lesson>/
        lesson.mdx
        scene.json
        quiz.yaml
        practice.py
        glossary.yaml
```

Har dars `Savol → Ko'r → Qil → Esla` formatiga amal qiladi.
`practice.py` boshlang'ich kod va tekshiruvlarni, `glossary.yaml` esa dars terminlarini saqlaydi.
`track.yaml` va `module.yaml` katalog nomlari, tartib, sarlavha va nashr holatini belgilaydi.
`lesson.mdx` frontmatter maydonlari va JSON/YAML fayllari uchun umumiy shartnomalar
`packages/content-schema/schemas/` ichida. Hozircha `lesson.mdx` o'zbekcha manba;
tarjima fayllarining joylashuvi keyingi localization vazifasida belgilanadi.

`make import-content` metadata va dars matnini PostgreSQL'ga idempotent yuklaydi.
`content_hash` barcha dars fayllaridan hisoblanadi; scene, quiz va glossary DB importi keyingi M2 vazifalarida.
