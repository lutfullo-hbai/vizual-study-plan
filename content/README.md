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
        translations/
          ru.mdx
          en.mdx
```

Har dars `Savol → Ko'r → Qil → Esla` formatiga amal qiladi.
`practice.py` boshlang'ich kodni, ixtiyoriy `practice.yaml` esa tekshiruv
testlarini (Pyodide assertlari), `glossary.yaml` esa dars terminlarini saqlaydi.
`track.yaml` va `module.yaml` katalog nomlari, tartib, sarlavha va nashr holatini belgilaydi.
`lesson.mdx` frontmatter maydonlari va JSON/YAML fayllari uchun umumiy shartnomalar
`packages/content-schema/schemas/` ichida.

Manba tili o'zbekcha: `lesson.mdx`, `track.yaml` va `module.yaml` dagi asosiy
`title`/`summary` maydonlari `uz` hisoblanadi. Rus va ingliz tillari:

- `track.yaml`/`module.yaml` ichida `translations: [{locale, title, summary}]`;
- har darsda `translations/ru.mdx` va `translations/en.mdx`, frontmatter
  `title` va ixtiyoriy `summary` bilan.

`ru` va `en` fayllari majburiy. `make content-lint` ularning mavjudligini,
frontmatter sxemasini, jumla uzunligini, taqiqlangan iboralarni va
`<GlossaryTip>` havolalarini tekshiradi.

`make import-content` metadata, dars matni va glossary terminlarini idempotent yuklaydi.
Barcha tillar `locale` bo'yicha upsert qilinadi. Glossary `slug`+`locale` bo'yicha
upsert qilinadi; yo'q terminlar saqlanadi. Ta'riflar `short_definition`/`long_definition`
ustunlariga tushadi; scene va quiz importi keyingi M2 vazifalarida.

Katalog va roadmap endpointlari `locale=uz|ru|en` query parametrini oladi.
So'ralgan tarjima bo'lmasa, javob `uz` manbasiga qaytadi. Glossary endpointlari
`locale` bo'yicha aniq terminni qaytaradi:
`GET /api/v1/glossary?locale=uz&cursor=&limit=` va
`GET /api/v1/glossary/{slug}?locale=uz`.

`make content-lint` JSON Schema, tuzilma, 15 so'zli jumla chegarasi, taqiqlangan
iboralar, glossary ishoralari va `practice.py` sintaksisini tekshiradi.
Glossary ishorasi: `<GlossaryTip term="slug">`. Bitta g'oya, bolalar testi,
klaviatura va pedagogik tasdiq inson review'ini talab qiladi. Tarjimalar nashr
qilishdan oldin ona tilida so'zlashuvchi reviewer tomonidan tekshirilishi kerak.
