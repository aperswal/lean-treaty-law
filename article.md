# how i checked 8,171 UN treaties for mistakes (8 confirmed errors)

I found 8 references to articles or paragraphs that don't exist, in treaties that countries registered with the UN. Anyone applying a rule that contains one of these references has to work out which article or paragraph the drafters meant. 5 other treaties set different day or month limits for the same rule in different languages, which in 1 tax treaty changes whether a worker pays tax in the country where they work.

Countries register treaties with the UN so that anyone can read them. The UN prints them in the UN Treaty Series, which has 3,224 volumes of scanned pages starting in 1946. A treaty appears there in the languages the countries signed it in, and the UN adds its own English or French translation when the countries didn't sign in that language. People read these treaties one at a time, so they notice a reference to a missing article only when they look that article up.

Article 28 of a tax treaty that France and Nigeria signed in 1990 lets France apply the treaty to its overseas territories. It also says the treaty stops applying there if France or Nigeria ends the treaty "under Article 31", but the treaty has only 30 articles.

![Article 28(2) of UNTS 28607 in English, citing Article 31](media/figures/28607-en.png)

France and Nigeria also signed a French text, and it refers to Article 31 too, so both signed texts have the error.

![The French text of the same paragraph, citing l'article 31](media/figures/28607-fr.png)

But the article that lets France or Nigeria end the treaty is Article 30.

![Article 30, Termination, the last article of UNTS 28607](media/figures/28607-end.png)

So a lawyer applying Article 28 has to guess whether the drafters meant Article 30. Finding errors like this one means looking up each reference a treaty makes to its own articles, so I wrote a program to do that. My program finds each sentence where a treaty refers to one of its own articles or paragraphs, such as "subject to paragraph 4 of Article 21", and reports the ones that name an article or paragraph the treaty doesn't have.

![16,206 treaties, 8,171 checked, 37,342 references, 8 that point at nothing](media/figures/funnel.svg)

## My program checks only treaties whose scanned text is complete

The first and hardest step was turning the scanned pages into correct text. The UN prints English and French on facing pages and puts its footnotes inside the treaty text. Software that converts scans to text also turns the Roman numeral "II" into "11". A page the software misread looks the same as an error the drafters made, so I made the program skip any treaty whose text might be wrong.

That is why the program checks a treaty only when its text meets 4 conditions: every article from 1 to the last is there, the text ends with the signatures, the treaty doesn't change another treaty, and every article a UN footnote names is in the text. I added the third condition because a treaty that changes another treaty refers to the articles of that other treaty. The treaty between France and Nigeria met all 4 conditions, so the program went on to check its reference to Article 31.

The program checks only the references a treaty makes to its own articles and paragraphs. It skips references to other documents, such as "the said Agreement", because it has a list of articles only for the treaty it is checking. The program found 16,206 treaties in the series, and 8,171 of them met all 4 conditions. Those 8,171 treaties make 37,342 references to their own articles and paragraphs.

My first run of the program reported 67 references to articles or paragraphs that seemed to be missing. I read each one, and for each mistake the program had made, I changed the program and added a test that fails if the program makes that mistake again. The Organisation for Economic Co-operation and Development publishes a Model Tax Convention, and countries copy its sentences into their own tax treaties. 25 of the 67 references came from 1 of those sentences, "Except where the provisions of Article 9, paragraph 7 of Article 11". The program recorded that sentence as a reference to "Article 9, paragraph 7", but the sentence names Article 9 and then paragraph 7 of Article 11. Another 9 came from UN footnotes that name an article the program had failed to find in the treaty text. After those fixes, 8 references were left.

I then checked those 8 references in 2 more ways. The first check used Lean, which is software that checks mathematical proofs. My program wrote each treaty's articles and references into Lean files, along with a proof that lists which of the 37,342 references name an article or paragraph the treaty doesn't have. Lean checked that proof and found no error, and the proof lists the same 8 references. Then I read all 8 on the scanned pages and in the other language texts, because the program works from converted text, which can differ from the page. That reading showed that all 8 are errors in the printed text.

## A UN translation copies article 14 from another treaty that Denmark and Switzerland signed the same day

Denmark and Switzerland signed 2 tax treaties in Berne on 14 January 1957. The first, on income, has the UN registration number 4160 and 14 articles. Its article 11 lets Denmark apply the treaty to the Faroe Islands and Greenland. That article says the treaty stops applying there on "denunciation of this Convention under article 14 hereof", and the reference is correct because the article that lets either country end the treaty is article 14.

![UNTS 4160, the income convention, citing article 14](media/figures/4160-en.png)

The second treaty, on inheritance, has the UN registration number 4161. Article 6 of the UN's English translation repeats the same sentence word for word, so it refers to article 14 in a treaty with only 8 articles.

![UNTS 4161, the inheritance convention, citing article 14](media/figures/4161-en.png)

Denmark and Switzerland signed the inheritance treaty in Danish and German, and both signed texts refer to paragraph 2 of article 8, the treaty's last article. The Danish text says "artikel 8, stykke 2", and the German text says "Artikel 8, Absatz 2".

![The Danish text of UNTS 4161, citing artikel 8, stykke 2](media/figures/4161-da.png)

So the error came from the UN's translation, and the UN's French translation also refers to article 14.

## 6 more treaties refer to articles or paragraphs they don't have

The Soviet Union and Malaysia signed a tax treaty in 1987, UN registration number 26712. Paragraph 7 of its Article 11 says Malaysia doesn't tax film rentals, "subject to paragraph 4 of Article 21". Article 21 has only 3 paragraphs, though, and paragraph 3 covers the duty on film rentals. Both signed texts have the error, since the Malay text also says "perenggan 4 Perkara 21".

![UNTS 26712 in English](media/figures/26712-en.png)

![UNTS 26712 in Malay](media/figures/26712-ms.png)

Brazil and Portugal signed a tax treaty in 2000, UN registration number 38005, and attached a protocol of extra terms to it. The protocol in the UN's English translation defines the Portuguese local tax "with reference to article 2 (3) (b)". That reference is wrong because Article 2 has only 2 paragraphs, and item (b) of paragraph 1 lists the tax. The signed Portuguese text has the same error, "Artigo 2º, nº 3, alínea b)", even though another part of the same treaty has the correct reference, "alínea b) do nº 1 do Artigo 2º".

![UNTS 38005 in English](media/figures/38005-en.png)

![UNTS 38005 in Portuguese](media/figures/38005-pt.png)

The Pan American Health Organization and Saint Lucia signed a treaty in 1981 on health help after a major natural disaster, UN registration number 21317. Its Article VII says the organization's staff give advice "in accordance with article IV, paragraph 4", but Article IV has only 3 paragraphs. No other language text shows which article the drafters meant, because the treaty exists only in English. My guess is that the drafters meant paragraph 4 of Article V, which covers the organization's staff.

![UNTS 21317](media/figures/21317-en.png)

Countries signed a treaty in 2000 that set up the International Organisation for the Development of Fisheries in Eastern and Central Europe, UN registration number 38415. Its Article 9 allows observers under "the Rules of Procedure adopted under Article 7, paragraph 12". Article 7 of the French text has 12 paragraphs, and paragraph 12 covers the Rules of Procedure. The signed English text has the words of 2 of those paragraphs in 1 paragraph, so its Article 7 ends at paragraph 11.

![UNTS 38415](media/figures/38415-en.png)

Belgium and Sweden signed a tax treaty in French and Swedish in 1991, UN registration number 36304. The UN's English translation refers to "article 12, paragraph 6", but Article 12 has only 5 paragraphs. Both signed texts say paragraph 5, "paragraphe 5" in French and "punkt 5" in Swedish, so the error is in the UN's English translation.

![UNTS 36304 in English](media/figures/36304-en.png)

![UNTS 36304 in French](media/figures/36304-fr.png)

The Nordic countries signed a tax treaty in 1996, UN registration number 40316. The UN's English translation says interest doesn't include "dividends under article 6, paragraph 6". Article 6 covers income from land, though, and the signed Norwegian and Swedish texts refer to article 10, the article on dividends.

![UNTS 40316 in English](media/figures/40316-en.png)

![UNTS 40316 in Swedish](media/figures/40316-sv.png)

## 5 treaties set different day or month limits in different languages

When countries make 2 language texts equally binding, a different number in each text gives the treaty 2 different rules, so I also compared the numbers across each treaty's language texts.

Venezuela and the Czech Republic have a tax treaty on income, UN registration number 39779, whose English and Spanish texts are equally binding. Its Article 15 says when a person working in the other country pays tax there. The English text lets the other country tax a worker's pay once the worker spends more than 153 days there in any 12 months, but the Spanish text sets that limit at 183 days.

![UNTS 39779-en](media/figures/39779-en.png)

![UNTS 39779-es](media/figures/39779-es.png)

So Venezuela can tax the pay of a Czech engineer who works there for 170 days within 12 months under the English text, and can't under the Spanish text.

The 1974 Code of Conduct for Liner Conferences is a treaty on groups of shipping lines that set freight rates together, and its English and French texts are equally binding too. Its Article 14 makes one of these groups wait at least 10 months between freight rate increases in the English text, but 12 months in the French text. So a group that raises its rates again after 11 months follows the English text and breaks the French text.

The other 3 treaties have French texts that the UN translated, and each French translation sets a different limit from the English text the countries signed. Estonia and Turkey signed a defence treaty in 2002 whose Article 7 makes the visiting country pay for hospital stays longer than 7 days in the English text, but longer than 70 days in the French text. A 1989 treaty between Australia and Portugal on help in criminal cases protects a witness from arrest in its Article 9. That protection ends 45 days after the authorities stop needing the witness under the English text, and 30 days after under the French text. Bulgaria and Ghana signed a visa treaty in 1984 whose Article 4 gives members of government and members of parliament visas for stays of 80 days in the English text, but 90 days in the French text.

My comparison also found 15 references where the language texts of a treaty name different articles, including 2 in the Revised Treaty of the Economic Community of West African States and 1 in the Convention on the Limitation Period in the International Sale of Goods.

The code, the proofs and the results are public at the link below, so anyone can run Lean on the 78 proof files my program wrote and get the same 8 references.

- [github.com/aperswal/lean-treaty-law](https://github.com/aperswal/lean-treaty-law)
