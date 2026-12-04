# Racing Post News – RSS se skutečnými nadpisy

GitHub Action každých 30 minut stáhne jednou veřejnou news sitemapu Racing Post
(`/sitemaps/news-sitemap.xml`) a vytvoří `docs/feed.xml` s pravými nadpisy, datem a obrázkem.

Adresa kanálu (GitHub Pages): `https://strastcz.github.io/racingpost-rss/feed.xml`

## Aktuální řešení (od 4. 12. 2026)

Kanál teď vyrábí Google Apps Script web app (projekt „Racing Post RSS“ ve tvém Google účtu),
kód je v `apps-script/Code.gs`. GitHub Action je vypnutá a repozitář je archivovaný.
