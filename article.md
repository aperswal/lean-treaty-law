# Eight treaties that cite text that isn't there

In 1990, France and Nigeria signed a tax treaty. Article 28 lets France extend it to its overseas territories, and says the extension ends if the treaty is denounced "under Article 31". The treaty has 30 articles.

![Article 28(2) of UNTS 28607 in English, citing Article 31](media/figures/28607-en.png)

The French text, which is equally authentic, says the same thing:

![The French text of the same paragraph, citing l'article 31](media/figures/28607-fr.png)

The termination clause is Article 30, the last article in the treaty:

![Article 30, Termination, the last article of UNTS 28607](media/figures/28607-end.png)

I found this one, and seven more like it, by checking every treaty in the United Nations Treaty Series with Lean, a proof checker.

![16,206 treaties, 8,171 checked, 37,342 references, 8 that point at nothing](media/figures/funnel.svg)

The 80-second version: [media/lean-treaty-law.mp4](media/lean-treaty-law.mp4).

## How the check works

A treaty is full of sentences like "subject to paragraph 4 of Article 21". That sentence works only if Article 21 has a paragraph 4.

So I turned each treaty into data: which articles and paragraphs it has, and which ones it cites. Each treaty becomes a value in Lean. A theorem lists the references that point at nothing, and Lean's kernel proves it. All 78 Lean files pass.

The proof is the easy part. The hard part is reading 3,224 volumes of scanned paper correctly. English and French sit on facing pages, UN footnotes are mixed into the text, and OCR turns "II" into "11". A misread page looks exactly like a drafting error, so the parser stays quiet when it is unsure. It checks a treaty only when it found every article from 1 to the last, the treaty ends in its signature block, it does not amend another treaty, and every article a UN footnote mentions is there.

It also sets aside any citation that points at another instrument: "Article 59 of CIV", "Decree No. 535 of 1980, Article 38", "the said Agreement", "its article 18".

That left 8,171 treaties and 37,342 references. Lean found 8 that point at nothing. I read all 8 against the scanned pages and the other language versions printed beside them. All 8 are real.

Getting there took several rounds. The first full run flagged 67 references. I read each one, found what the parser got wrong, and wrote a rule and a test for it. Twenty-five came from one sentence in the OECD model tax convention, "Except where the provisions of Article 9, paragraph 7 of Article 11...", which a naive parser reads as "Article 9, paragraph 7". Another nine came from UN footnotes naming an article the parser had missed.

## The sister treaty

On 14 January 1957, Denmark and Switzerland signed two tax conventions in Berne. The income convention, UNTS 4160, has 14 articles. Its article 11 lets Denmark extend it to the Faroe Islands and Greenland, and ends that extension on "denunciation of this Convention under article 14 hereof". That is correct. Article 14 is the denunciation article.

![UNTS 4160, the income convention, citing article 14](media/figures/4160-en.png)

The inheritance convention, UNTS 4161, has 8 articles. Its article 6 says the same thing, word for word, article 14 included.

![UNTS 4161, the inheritance convention, citing article 14](media/figures/4161-en.png)

The authentic texts are Danish and German. The Danish says "artikel 8, stykke 2", article 8, paragraph 2. The German says "Artikel 8, Absatz 2".

![The Danish text of UNTS 4161, citing artikel 8, stykke 2](media/figures/4161-da.png)

The signed treaty is right. The UN's English translation copied the sentence from the sister treaty and kept its number. The UN's French translation has the same mistake.

The same English translation has a second error that Lean can't see. Article 1, paragraph 5 says "Except as provided in article 5 hereof". The Danish and German say article 6. An article 5 exists, so the reference is wrong but still points at something. A structural proof can't catch that. Only reading can.

## All eight

Five errors are in texts governments signed.

| Treaty | The text says | The problem |
|---|---|---|
| UNTS 28607, France and Nigeria, 1990 | "under Article 31" | 30 articles, in English and French |
| UNTS 26712, USSR and Malaysia, 1987 | "paragraph 4 of Article 21" | Article 21 has 3 paragraphs, in English and Malay |
| UNTS 38005, Brazil and Portugal, 2000 | "article 2 (3) (b)" | Article 2 has 2 paragraphs, in Portuguese and the UN's English |
| UNTS 21317, PAHO and Saint Lucia, 1981 | "article IV, paragraph 4" | Article IV has 3 paragraphs, in English, the only language |
| UNTS 38415, EUROFISH, 2000 | "Article 7, paragraph 12" | Article 7 has 11 paragraphs in English and 12 in French |

Three errors are in the UN's own English translations. The authentic texts are right.

| Treaty | The translation says | The authentic texts say |
|---|---|---|
| UNTS 4161, Denmark and Switzerland, 1957 | "article 14" | article 8 (Danish, German) |
| UNTS 36304, Belgium and Sweden, 1991 | "article 12, paragraph 6" | paragraph 5 (French, Swedish) |
| UNTS 40316, Nordic tax convention, 1996 | "article 6, paragraph 6" | article 10, paragraph 6 (Norwegian, Swedish) |

**USSR and Malaysia.** Article 11(7) exempts film rentals from Malaysian tax "subject to paragraph 4 of Article 21". Article 21 has three paragraphs, and the third is the one about film-hire duty. The Malay text says "perenggan 4 Perkara 21".

![UNTS 26712 in English](media/figures/26712-en.png)
![UNTS 26712 in Malay](media/figures/26712-ms.png)

**Brazil and Portugal.** The protocol defines the Portuguese local tax "with reference to article 2 (3) (b)". Article 2 has two paragraphs, and the tax is listed in paragraph 1(b). The Portuguese original says the same wrong thing, "Artigo 2º, nº 3, alínea b)", while elsewhere the same convention cites the right place, "alínea b) do nº 1 do Artigo 2º".

![UNTS 38005 in English](media/figures/38005-en.png)
![UNTS 38005 in Portuguese](media/figures/38005-pt.png)

**PAHO and Saint Lucia.** This agreement covers emergency health help after a natural disaster. Article VII has PAHO staff giving advice "in accordance with article IV, paragraph 4". Article IV has three paragraphs. Article V, paragraph 4, about PAHO's staff, is the likely target.

![UNTS 21317](media/figures/21317-en.png)

**EUROFISH.** Article 9 invites observers under "the Rules of Procedure adopted under Article 7, paragraph 12". In French, Article 7 has 12 paragraphs and the twelfth adopts the Rules of Procedure. The English prints two of those paragraphs as one, so it has 11.

![UNTS 38415](media/figures/38415-en.png)

**Belgium and Sweden.** The UN's English says "article 12, paragraph 6". Article 12 has five paragraphs. The French says "paragraphe 5" and the Swedish says "punkt 5".

![UNTS 36304 in English](media/figures/36304-en.png)
![UNTS 36304 in French](media/figures/36304-fr.png)

**The Nordic convention.** The UN's English says interest excludes "dividends under article 6, paragraph 6". Article 6 is about income from land. The Norwegian and Swedish say article 10, the dividends article.

![UNTS 40316 in English](media/figures/40316-en.png)
![UNTS 40316 in Swedish](media/figures/40316-sv.png)

## Limits

Lean proves a reference points at nothing. It can't prove a reference points at the right thing, as the "article 5" in the Danish convention shows. About half the treaties failed the parser's rules and weren't checked, so 8 is a floor.

The UN prints the authentic texts beside its translations, and the translations aren't the law. They are what most people read.

The code, the proofs and every result file are in this repo. `results/faults.csv` lists the 8.
