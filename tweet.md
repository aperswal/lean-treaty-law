I formalized the UN Treaty Series in Lean.

16,206 treaties from 3,224 volumes, back to 1946. 37,342 cross-references were checked by the Lean kernel, and 8 point at articles that don't exist, each confirmed against the scan.

I also traced each one to its source: 5 are in signed texts, 3 in the UN's own translations. Full writeup below.

---

France and Nigeria's 1990 tax treaty cites Article 31. It has 30, in English and in French.

A 1957 Danish-Swiss convention cites article 14. It has 8. The UN translator copied the sentence from a sister treaty signed the same day.

Every error, with the scanned page:
https://github.com/aperswal/lean-treaty-law/blob/main/article.md

---

Each treaty becomes data: the articles it has and the ones it cites. Lean proves which citations miss.

The errors have sat in these treaties for decades. Now a proof checker finds them.

🇺🇳 UN Treaty Series in Lean:
https://github.com/aperswal/lean-treaty-law
