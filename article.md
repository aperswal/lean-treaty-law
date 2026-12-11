# how i checked 8,171 UN treaties for mistakes (8 confirmed errors)

I found 8 references in treaties registered with the UN to articles or paragraphs that don't exist, so anyone applying one of those 8 rules has to guess which part the drafters meant. I also found 5 other treaties that set different numbers for the same rule in different languages, so the number a reader gets depends on which language version they open.

Countries register their treaties with the UN so that anyone can read them, and the UN prints them in the UN Treaty Series, 3,224 volumes of scanned pages going back to 1946. The series prints each treaty in the languages the countries signed it in, and the UN adds its own English and French translations when the treaty has none. People read these treaties one at a time, so they notice a reference to a missing article only when they stop to look it up.

A tax treaty that France and Nigeria signed in 1990 has one of these references in its Article 28. That article lets France apply the treaty to its overseas territories, and says the treaty stops applying there if France or Nigeria ends the treaty "under Article 31", but the treaty has only 30 articles.

![Article 28(2) of UNTS 28607 in English, citing Article 31](media/figures/28607-en.png)

France and Nigeria also signed a French text, and it refers to Article 31 too.

![The French text of the same paragraph, citing l'article 31](media/figures/28607-fr.png)

The article that ends the treaty is Article 30.

![Article 30, Termination, the last article of UNTS 28607](media/figures/28607-end.png)

So a lawyer applying Article 28 has to work out alone whether the drafters meant Article 30. I built a program that checks each treaty's references against the articles that treaty has, because a program checks each reference in a treaty, not only the ones a reader stops on.

![16,206 treaties, 8,171 checked, 37,342 references, 8 that point at nothing](media/figures/funnel.svg)

## My program checks only treaties whose scanned text is complete

A treaty refers to its own parts in sentences like "subject to paragraph 4 of Article 21", and that sentence makes sense only if Article 21 has a paragraph 4. My program lists which articles and paragraphs each treaty has and which ones it refers to.

The hardest step was turning the scanned pages into correct text, because English and French appear on facing pages, UN footnotes appear inside the treaty text, and the software that converts the scans to text turns "II" into "11". A page with a scan error looks the same as a mistake the drafters made, so I made the program skip any treaty whose text might be wrong. The program checks a treaty only when it finds every article from 1 to the last, the text ends in the signature block, the treaty doesn't amend another treaty, and every article a UN footnote names is in the text. If a treaty fails any one of these 4 rules, the program skips the whole treaty. The France and Nigeria treaty passed all 4, with Articles 1 to 30 all present, so the program went on to check its reference to Article 31.

I left out amending treaties because they refer to the articles of the treaty they change. The program also skips references to other documents, such as "the said Agreement", because it lists only the articles of the treaty it is checking. 8,171 of the 16,206 treaties the program found in the series passed all 4 rules, and the program checked only those.

The first time I ran the program on the whole series, it flagged 67 references. I read each one, found what the program got wrong, and added a rule and a test so the same mistake can't come back. 25 of the 67 came from a single sentence that tax treaties copy from the Model Tax Convention of the Organisation for Economic Co-operation and Development. That sentence says "Except where the provisions of Article 9, paragraph 7 of Article 11", and the program recorded it as a reference to "Article 9, paragraph 7" when the sentence names Article 9 and paragraph 7 of Article 11. Another 9 came from UN footnotes that name an article the program had missed. I fixed the program in several rounds like these until 8 references were left.

Lean is software that checks mathematical proofs. My program then wrote each treaty's articles and references into Lean files, along with a proof that lists which of the 37,342 references in those treaties name an article or paragraph the treaty doesn't have. Lean checked that proof, so anyone can rerun the check and get the same 8 references. I read all 8 against the scanned pages and the other language versions beside them, because the program works from converted text and not from the page itself. All 8 turned out to be errors in the printed text.

## A UN translation repeats an article number from a convention signed the same day

Denmark and Switzerland signed 2 tax conventions in Berne on 14 January 1957. The first, on income, has the UN number 4160 and 14 articles. Its article 11 lets Denmark apply the convention to the Faroe Islands and Greenland, and stops it applying there on "denunciation of this Convention under article 14 hereof", which is correct because article 14 is the article that lets either country end the convention.

![UNTS 4160, the income convention, citing article 14](media/figures/4160-en.png)

The second, on inheritance, has the UN number 4161 and only 8 articles. Even so, the English text of its article 6 repeats the same sentence word for word, so it refers to an article 14 that this convention doesn't have.

![UNTS 4161, the inheritance convention, citing article 14](media/figures/4161-en.png)

Denmark and Switzerland signed the inheritance convention in Danish and German, and both signed texts refer to article 8, paragraph 2. In Danish it reads "artikel 8, stykke 2", and in German "Artikel 8, Absatz 2".

![The Danish text of UNTS 4161, citing artikel 8, stykke 2](media/figures/4161-da.png)

So the error belongs to the UN's English translation and not to the signed texts. The UN's French translation has the same error.

## 6 more treaties refer to articles or paragraphs they don't have

4 of these 6 errors are in texts that governments signed, while the UN's English translations hold the other 2.

The Soviet Union and Malaysia signed a tax treaty in 1987, UN number 26712. Its Article 11(7) frees film rentals from Malaysian tax "subject to paragraph 4 of Article 21". But Article 21 has only 3 paragraphs, and paragraph 3 covers the duty on film rentals. The signed Malay text also says "perenggan 4 Perkara 21".

![UNTS 26712 in English](media/figures/26712-en.png)

![UNTS 26712 in Malay](media/figures/26712-ms.png)

Brazil and Portugal signed a tax convention in 2000, UN number 38005. In the UN's English translation, its protocol defines the Portuguese local tax "with reference to article 2 (3) (b)". But Article 2 has only 2 paragraphs, and paragraph 1(b) lists the tax. The signed Portuguese text has the same error, "Artigo 2º, nº 3, alínea b)", even though another part of the same convention gets it right with "alínea b) do nº 1 do Artigo 2º".

![UNTS 38005 in English](media/figures/38005-en.png)

![UNTS 38005 in Portuguese](media/figures/38005-pt.png)

The Pan American Health Organization and Saint Lucia signed an agreement on emergency health help in 1981, UN number 21317. Its Article VII has the organization's staff advise "in accordance with article IV, paragraph 4", but Article IV has only 3 paragraphs. Since the agreement exists only in English, no other language version shows which article the drafters meant. The drafters probably meant Article V, paragraph 4, which covers the organization's staff.

![UNTS 21317](media/figures/21317-en.png)

An agreement in 2000 set up the International Organisation for the Development of Fisheries in Eastern and Central Europe, UN number 38415. Its Article 9 provides for observers under "the Rules of Procedure adopted under Article 7, paragraph 12". In the French text, Article 7 has 12 paragraphs, and paragraph 12 covers the Rules of Procedure. But the English text joins 2 of those paragraphs into 1, so its Article 7 ends at paragraph 11.

![UNTS 38415](media/figures/38415-en.png)

Belgium and Sweden signed a tax convention in 1991, UN number 36304. Its UN English translation refers to "article 12, paragraph 6", but Article 12 has only 5 paragraphs. Both signed texts say paragraph 5, "paragraphe 5" in French and "punkt 5" in Swedish.

![UNTS 36304 in English](media/figures/36304-en.png)

![UNTS 36304 in French](media/figures/36304-fr.png)

The Nordic countries signed a tax convention in 1996, UN number 40316. Its UN English translation excludes "dividends under article 6, paragraph 6" from interest. But Article 6 covers income from land, and the signed Norwegian and Swedish texts refer to the dividends article, article 10.

![UNTS 40316 in English](media/figures/40316-en.png)

![UNTS 40316 in Swedish](media/figures/40316-sv.png)

## The English and Spanish texts of a tax treaty set different day limits

I also compared the numbers in each treaty's language versions, because when countries make 2 language texts equally binding, a different number in each text gives 2 different rules.

Venezuela and the Czech Republic have a tax treaty on income, UN number 39779, whose English and Spanish texts are equally binding. Its Article 15 says when a person working in the other country pays tax there. Under the English text, a worker who spends more than 153 days in the other country in any 12 months gives that country the right to tax their pay, while in the Spanish text that line is 183 days.

![UNTS 39779-en](media/figures/39779-en.png)

![UNTS 39779-es](media/figures/39779-es.png)

So if a Czech engineer works 170 days in Venezuela within 12 months, those 170 days let Venezuela tax their pay under the English text but not under the Spanish text.

4 other treaties also set different numbers in different languages. One is the 1974 Code of Conduct for Liner Conferences, a convention on groups of shipping lines that set freight rates together, and its English and French texts are equally binding. Its Article 14 requires such a group to wait at least 10 months before raising its freight rates again in the English text, and 12 months in the French text.

In the other 3 treaties, the French version is a UN translation. Estonia and Turkey signed a defence agreement in 2002 that makes the visiting country pay for a hospital stay longer than 7 days in English, and longer than 70 days in French. A 1989 treaty between Australia and Portugal on help in criminal cases protects a witness from arrest until 45 days after the authorities no longer need them in English, and 30 days after in French. Bulgaria and Ghana signed a visa agreement in 1984 that gives government ministers and members of parliament visas for stays of 80 days in English and 90 days in French.

Language versions also refer to different articles in 15 more places. The Revised Treaty of the Economic Community of West African States has 2 of them, and the UN Convention on the Limitation Period in the International Sale of Goods has 1.

The code, the proofs and the results are public, and Lean finds no error in any of the 78 proof files.

- [github.com/aperswal/lean-treaty-law](https://github.com/aperswal/lean-treaty-law)
