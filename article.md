# Mistakes I found in the UN Treaty Series

I checked every treaty in the UN Treaty Series and found 8 references that point to articles or paragraphs that don't exist. I also found 5 treaties whose language versions set different numbers for the same rule, including a tax treaty that says 153 days in English and 183 days in Spanish.

The clearest case is a tax treaty that France and Nigeria signed in 1990. Article 28 lets France extend the treaty to its overseas territories, and it ends that extension if the treaty is denounced "under Article 31". The treaty has 30 articles.

![Article 28(2) of UNTS 28607 in English, citing Article 31](media/figures/28607-en.png)

The French text is equally binding, and it cites Article 31 too.

![The French text of the same paragraph, citing l'article 31](media/figures/28607-fr.png)

The article that ends the treaty is Article 30, which is also the last article.

![Article 30, Termination, the last article of UNTS 28607](media/figures/28607-end.png)

The UN has published every treaty registered with it since 1946, in 3,224 volumes of scanned pages. People read these treaties one at a time, so a reference to a missing article gets caught only when a reader stops to look it up. This matters because a broken reference leaves the person applying the treaty to guess which rule the drafters meant.

So I built a program that reads every treaty in the series and checks each reference against the articles the treaty has. Out of 8,171 treaties and 37,342 references, 8 references point at nothing.

![16,206 treaties, 8,171 checked, 37,342 references, 8 that point at nothing](media/figures/funnel.svg)

## How I checked them

A treaty refers to its own parts in sentences like "subject to paragraph 4 of Article 21", and that sentence works only if Article 21 has a paragraph 4. My program records which articles and paragraphs each treaty has and which ones it cites. Lean, a program that checks mathematical proofs, then confirms the list of references in each treaty that point at nothing.

Reading the scanned pages correctly took most of the work. English and French sit on facing pages, UN footnotes are mixed into the treaty text, and the text recognition reads "II" as "11". A misread page looks the same as a drafting error, so the program skips any treaty it might have misread. It checks a treaty only when it found every article from 1 to the last, the treaty ends in its signature block, the treaty doesn't amend another treaty, and every article a UN footnote mentions is there. It also skips references to other documents, such as "Article 59 of CIV" and "the said Agreement".

The first full run flagged 67 references. I read each one, found what the program got wrong, and added a rule and a test for it. One sentence in the OECD model tax convention caused 25 of them, because "Except where the provisions of Article 9, paragraph 7 of Article 11" reads as "Article 9, paragraph 7" when the program looks only at neighbouring words. UN footnotes that name an article the program had missed caused 9 more. After those fixes, 8 references were left. I read all 8 against the scanned pages and the other language versions printed beside them, and all 8 are errors in the text.

## The sister treaty

On 14 January 1957, Denmark and Switzerland signed two tax conventions in Berne. The income convention, UNTS 4160, has 14 articles. Its article 11 lets Denmark extend the convention to the Faroe Islands and Greenland, and ends that extension on "denunciation of this Convention under article 14 hereof", which is correct because article 14 is the denunciation article.

![UNTS 4160, the income convention, citing article 14](media/figures/4160-en.png)

The inheritance convention, UNTS 4161, has 8 articles, but its article 6 repeats the same sentence word for word, including article 14.

![UNTS 4161, the inheritance convention, citing article 14](media/figures/4161-en.png)

The signed texts of the inheritance convention are in Danish and German, and both cite article 8, paragraph 2. The Danish says "artikel 8, stykke 2" and the German says "Artikel 8, Absatz 2".

![The Danish text of UNTS 4161, citing artikel 8, stykke 2](media/figures/4161-da.png)

So the signed treaty is correct, and the error is in the UN's English translation, which copied the sentence from the sister treaty and kept its article number. The UN's French translation has the same error.

## The other six

Four of the other six errors are in texts that governments signed, and two are in the UN's English translations.

The 1987 tax treaty between the USSR and Malaysia, UNTS 26712, exempts film rentals from Malaysian tax in Article 11(7) "subject to paragraph 4 of Article 21". Article 21 has 3 paragraphs, and the third covers the film-hire duty. The signed Malay text says "perenggan 4 Perkara 21" as well, so the error is in both signed languages.

![UNTS 26712 in English](media/figures/26712-en.png)

![UNTS 26712 in Malay](media/figures/26712-ms.png)

The 2000 tax convention between Brazil and Portugal, UNTS 38005, defines the Portuguese local tax in its protocol "with reference to article 2 (3) (b)". Article 2 has 2 paragraphs, and the tax is listed in paragraph 1(b). The Portuguese original has the same error, "Artigo 2º, nº 3, alínea b)", although another part of the same convention cites the correct place, "alínea b) do nº 1 do Artigo 2º".

![UNTS 38005 in English](media/figures/38005-en.png)

![UNTS 38005 in Portuguese](media/figures/38005-pt.png)

The 1981 agreement between the Pan American Health Organization and Saint Lucia, UNTS 21317, covers emergency health help after a natural disaster. Article VII has the organization's staff give advice "in accordance with article IV, paragraph 4", but Article IV has 3 paragraphs. The agreement exists only in English, and Article V, paragraph 4, which covers the organization's staff, is the likely target.

![UNTS 21317](media/figures/21317-en.png)

The 2000 agreement that set up EUROFISH, UNTS 38415, invites observers in Article 9 under "the Rules of Procedure adopted under Article 7, paragraph 12". The French text of Article 7 has 12 paragraphs, and the twelfth adopts the Rules of Procedure. The English text prints 2 of those paragraphs as one, so its Article 7 ends at paragraph 11.

![UNTS 38415](media/figures/38415-en.png)

The 1991 convention between Belgium and Sweden, UNTS 36304, cites "article 12, paragraph 6" in the UN's English translation. Article 12 has 5 paragraphs, and the signed French and Swedish texts say paragraph 5, "paragraphe 5" and "punkt 5".

![UNTS 36304 in English](media/figures/36304-en.png)

![UNTS 36304 in French](media/figures/36304-fr.png)

The 1996 Nordic tax convention, UNTS 40316, excludes "dividends under article 6, paragraph 6" from interest in the UN's English translation. Article 6 covers income from land, and the signed Norwegian and Swedish texts point to article 10, which covers dividends.

![UNTS 40316 in English](media/figures/40316-en.png)

![UNTS 40316 in Swedish](media/figures/40316-sv.png)

## When the languages disagree

A treaty signed in two languages has two texts that are equally binding, so I also compared the numbers in each treaty's language versions.

The income tax treaty between Venezuela and the Czech Republic, UNTS 39779, decides in Article 15 when someone working in the other country pays tax there. The English text keeps a worker taxed only at home if they spend no more than 153 days in the other country in any 12 months, and the Spanish text says 183 days. Both texts are binding.

![UNTS 39779-en](media/figures/39779-en.png)

![UNTS 39779-es](media/figures/39779-es.png)

So a Czech engineer who works 170 days in Venezuela can be taxed in Venezuela under the English text and not under the Spanish text.

Four more treaties set different numbers in different languages. Article 14 of the 1974 Code of Conduct for Liner Conferences says 10 months in English and 12 months in French, and both texts are binding. The other three differences are in the UN's French translations. Article 7 of the 2002 defence agreement between Estonia and Turkey says 70 days where the English says 7. Article 9 of the 1989 treaty between Australia and Portugal on help in criminal cases says 30 days where the English says 45, and Article 4 of the 1984 visa agreement between Bulgaria and Ghana says 90 days where the English says 80.

The language versions also point to different articles in 15 more places, including in the ECOWAS Revised Treaty and the UN Convention on the Limitation Period in the International Sale of Goods. All 78 Lean proof files pass, and every result is public.

- Code, proofs and results: [github.com/aperswal/lean-treaty-law](https://github.com/aperswal/lean-treaty-law)
