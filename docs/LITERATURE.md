# Patient Zero - literature scan (2026-12-13)

Question: do influencers/streamers LEAD or FOLLOW the narratives they amplify, and how has that been measured?
19 sources, each found by web search and checked against an abstract, repository record or publisher page.
**Depth:** almost everything here was read at abstract or summary level. Full text was not read for the DiResta book,
the Long Fuse report, Meme-tracking or Ante 2023. Check exact numbers against the paper before quoting them.

---

## 1. Influencer-crowd dynamics (DiResta, SIO/EIP, "repeat spreaders")

**1. DiResta, R. (2024). *Invisible Rulers: The People Who Turn Lies into Reality*. PublicAffairs.**
https://www.hachettebookgroup.com/titles/renee-diresta/invisible-rulers/9781541703377/ (review: https://justsecurity.org/99180/book-review-invisible-rulers)
A synthesis, not an empirical paper. It argues that public opinion is now shaped by an "influencer-algorithm-crowd"
system of niche propagandists ("if you make it trend, you make it true"), and that this produces separate "bespoke
realities". Its case studies are anti-vax activism, 2020 election denial and "great replacement" theory.
*Borrow:* the framing. Influencers and crowds co-produce narratives, so "lead vs follow" is a question you can test,
not something to assume. Cite it as the motivating frame. Do not cite it as evidence.

**2. Election Integrity Partnership (2021). *The Long Fuse: Misinformation and the 2020 Election*. Stanford Digital Repository.**
https://purl.stanford.edu/tr171zs0069 (summary: https://www.atlanticcouncil.org/in-depth-research-reports/the-long-fuse-eip-report/)
About 300 pages, built from real-time incident tickets. The main repeat spreaders were verified partisan media,
influencers and political figures. They amplified most incidents across several platforms and often amplified each
other.
*Borrow:* the incident-ticket idea, meaning one logged record per story with first-seen time, source accounts and
amplifiers. That is close to Patient Zero's X origin lookups. Cite for the term "repeat spreader".

**3. EIP (2020). "Repeat Offenders: Voting Misinformation on Twitter in the 2020 United States Election."**
https://www.eipartnership.net/2020/repeat-offenders
A pre-election analysis of tweets about 43 incidents. A small set of verified domestic accounts kept amplifying voting
misinformation, often taking it from hyper-partisan outlets.
*Borrow:* the "sourced from" step. The influencer was usually not the origin but a high-reach amplifier of upstream
outlets. That is the "follow" hypothesis in concrete form.

**4. Kennedy, I., Wack, M., Beers, A., Schafer, J. S., Garcia-Camargo, I., Spiro, E. S., & Starbird, K. (2022). "Repeat Spreaders and Election Delegitimization: A Comprehensive Dataset of Misinformation Tweets from the 2020 U.S. Election." *Journal of Quantitative Description: Digital Media*, 2. doi:10.51685/jqd.2022.013**
https://www.cip.uw.edu/2022/06/13/repeat-spreaders-election-delegitimization-2020-paper
The authors linked tweets to 456 story-level incidents (Sep-Nov 2020), mapped the interaction networks and ranked
repeat spreaders. 307 of the stories cast doubt on the election. 98 of the top 100 repeat spreaders backed Trump.
*Borrow:* a story-level unit of analysis with a curated story list. This is the closest published template for
Patient Zero's story set. Cite for method.

**5. Starbird, K., DiResta, R., & DeButts, M. "Influence and Improvisation: Participatory Disinformation during the 2020 US Election." *Social Media + Society*.**
https://par.nsf.gov/servlets/purl/10428073 (SIO page: https://cyber.fsi.stanford.edu/node/34835). The year was not confirmed in this scan; check it before citing.
Three qualitative and mixed-methods case studies of voter-fraud claims. Influencers "cultivate" audiences, and
audiences "improvise" by supplying evidence that influencers then amplify. The dynamics run both top-down and
bottom-up.
*Borrow:* the main competing hypothesis. "Audience leads, influencer amplifies" is a named, published mechanism, so
H-follow needs it as an explicit alternative. Starbird, Arif & Wilson (2019), "Disinformation as Collaborative Work"
(https://faculty.washington.edu/kstarbi/Disinformation-as-Collaborative-Work-Authors-Version.pdf), is its precursor.

## 2. Agenda-setting: "who leads whom" with time series

**6. Barberá, P., Casas, A., Nagler, J., Egan, P. J., Bonneau, R., Jost, J. T., & Tucker, J. A. (2019). "Who Leads? Who Follows? Measuring Issue Attention and Agenda Setting by Legislators and the Mass Public Using Social Media Data." *American Political Science Review*, 113(4), 883-901. doi:10.1017/S0003055419000352**
https://pmc.ncbi.nlm.nih.gov/articles/PMC7672368 (open access)
The authors topic-modelled tweets from members of the 113th Congress and from public groups (partisans, the
attentive public, a random sample), then used vector autoregression (VAR) on the daily topic-attention series.
Legislators follow more than they lead, mostly following their own supporters. This holds after controlling for
media.
*Borrow:* the closest published analogue to the title question. It supplies the VAR/impulse-response framing and the
habit of comparing leader-follower results against several publics. **Top cite.**

**7. Yang, Wang, Zhang, Shi & Wanta (2024). "Tracking attention about COVID-19 vaccines on Twitter and newspapers: A dynamic agenda-setting approach." *Telematics and Informatics Reports*, 13, 100122. doi:10.1016/j.teler.2024.100122**
https://digitalcommons.uri.edu/jor_facpubs/8
The authors fit LDA with 13 topics, then ran Granger tests on topic-size and valence series. Direction varied by
topic: 4 ran tweets to news, 4 ran news to tweets, and 5 ran both ways. Salience transferred more strongly than
valence.
*Borrow:* the warning that direction is topic-specific. Report lead/follow per story or story type, not just one
pooled verdict.

## 3. Event-study and difference-in-differences designs for influencer effects

**8. Ante, L. (2023). "How Elon Musk's Twitter activity moves cryptocurrency markets." *Technological Forecasting and Social Change*, 186. (RePEc record)**
https://ideas.repec.org/a/eee/tefoso/v186y2023ipas0040162522006333.html (author blog: https://blogs.law.ox.ac.uk/business-law-blog/blog/2021/04/musk-effect-cryptocurrency-markets)
A classic finance event study around single influencer posts. Abnormal returns and volume were measured in short
windows after each tweet (Dogecoin +8% at 5 minutes, peaking around 17% at 60 minutes for one event).
*Borrow:* the event-study machinery. That means a fixed pre-registered window, abnormal activity against an
estimation-window baseline, and reporting each event plus the average. Also useful as a comparison: one person's
mention can measurably move an audience.

**9. Russo, G., Verginer, L., Horta Ribeiro, M., & Casiraghi, G. (2023). "Spillover of Antisocial Behavior from Fringe Platforms: The Unintended Consequences of Community Banning." *ICWSM* 17(1), 742-753.**
https://arxiv.org/abs/2209.09803
A difference-in-differences design on about 70k Reddit users from three banned subreddits. Users also active on the
fringe platforms were compared with **matched** Reddit users. Fringe participation raised toxicity and activity in
related subreddits, and the effect grew with exposure.
*Borrow:* the closest template for Patient Zero's Reddit design (treated audience vs a matched non-audience, before
and after). Copy its matching covariates (prior activity, subreddit mix, account age) and its dose-response check.
**Top cite.**

**10. Krohn, R., & Weninger, T. (2022). "Subreddit Links Drive Community Creation and User Engagement on Reddit." *ICWSM* 16(1), 536-547.**
https://ojs.aaai.org/index.php/ICWSM/article/view/19313 (arXiv 2203.10155)
Observational analysis plus natural experiments across Reddit's history. A link from one community to another raises
activity in the linked community. About 10% of subreddits were created within a week of a link to a not-yet-existing
subreddit.
*Borrow:* evidence that a single cross-community mention has a measurable Reddit effect, plus their natural-experiment
timing logic. It is also a threat to plan for. A Reddit post *linking* a Hasan clip is a separate exposure channel
from the stream itself.

**11. Callaway, B., & Sant'Anna, P. H. C. (2021). "Difference-in-Differences with Multiple Time Periods." *Journal of Econometrics*, 225(2), 200-230.**
https://arxiv.org/abs/1803.09015 (R package `did`: https://cran.r-project.org/web/packages/did/vignettes/multi-period-did.html)
Treatment that starts at different times (staggered adoption) biases ordinary two-way fixed-effects DiD. The paper
estimates a separate effect for each group and period, then aggregates them into event-study curves, and allows
conditional parallel trends.
*Borrow:* each story's "first mention" happens at a different time, so Patient Zero is a staggered design. Use a
group-time estimator, or stack the stories so each is its own clean 2x2, rather than pooled two-way fixed effects.
**Top cite for method.**

## 4. Phrase/meme tracking, cascades and source identification

**12. Leskovec, J., Backstrom, L., & Kleinberg, J. (2009). "Meme-tracking and the dynamics of the news cycle." *KDD '09*, 497-506. doi:10.1145/1557019.1557077**
https://doi.org/10.1145/1557019.1557077 (slides: https://www.cs.cmu.edu/~jure/pubs/quotes-kdd09_slides.pdf)
The authors clustered variants of short quoted phrases across about 90M news and blog articles from the 2008
election. Phrase-attention peaks in the news led blogs by about 2.5 hours on average, though some phrases moved from
blogs to news.
*Borrow:* the phrase-variant clustering (graph of near-duplicate phrases) and the lag-between-peaks measure. Both
apply directly to "his phrasing spreads". **Top cite.**

**13. Gomez-Rodriguez, M., Leskovec, J., & Krause, A. (2010/2012). "Inferring Networks of Diffusion and Influence." *KDD '10*; *ACM TKDD* 2012.**
https://arxiv.org/abs/1006.0234 (code: https://snap.stanford.edu/netinf/)
NetInf infers who-copies-whom edges from timestamps alone, by fitting cascades to the data, without seeing links. On
MemeTracker data it finds a core-periphery structure in which mass media influences most blogs.
*Borrow:* the idea that "who leads" can be inferred from repeated timing across many stories. It is a possible later
extension. Optional for now.

**14. Shah, D., & Zaman, T. (2011). "Rumors in a Network: Who's the Culprit?" *IEEE Trans. Information Theory*.**
https://arxiv.org/abs/0909.4370
Introduces "rumor centrality", a maximum-likelihood source estimator under a susceptible-infected spread model.
Detection probability is bounded and can go to zero on line-like graphs.
*Borrow:* the formal "patient zero" literature, and its caution that even ideal source detection is probabilistic.
Treat X origin lookups as "earliest observed", not "true source".

**15. Pinto, P. C., Thiran, P., & Vetterli, M. (2012). "Locating the Source of Diffusion in Large-Scale Networks." *Physical Review Letters*, 109, 068702.**
https://arxiv.org/abs/1208.2534
The authors locate a source from arrival times at a sparse set of observers. Accuracy depends on how dense the
observers are and how many cascades are observed.
*Borrow:* a frame for the X lookups. A handful of manually checked accounts act as "sparse observers", so say plainly
that origin accuracy is limited by observer coverage.

**16. Bakshy, E., Hofman, J. M., Mason, W. A., & Watts, D. J. (2011). "Everyone's an Influencer: Quantifying Influence on Twitter." *WSDM '11*, 65-74.**
https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/b_h_m_w_WSDM_11.pdf
74M diffusion events from 1.6M users. Big cascades come from already-large accounts, but predicting *which* post
cascades is unreliable.
*Borrow:* a caution against cherry-picking stories. Pre-register the story list, because single high-profile
cascades are noisy.

## 5. Homophily vs influence (the core threat)

**17. Aral, S., Muchnik, L., & Sundararajan, A. (2009). "Distinguishing influence-based contagion from homophily-driven diffusion in dynamic networks." *PNAS*, 106(51), 21544-21549.**
https://pmc.ncbi.nlm.nih.gov/articles/pmid/20007780 (MIT: https://dspace.mit.edu/handle/1721.1/61390)
Dynamic matched-sample estimation on a 27.4M-user instant-messaging network. Naive methods overstated influence by
300-700%, and homophily explained more than half of the apparent contagion.
*Borrow:* the justification for the matched non-audience comparison, and the expected size of bias if matching is
skipped. **Top cite.**

**18. Shalizi, C. R., & Thomas, A. C. (2011). "Homophily and Contagion Are Generically Confounded in Observational Social Network Studies." *Sociological Methods & Research*, 40(2), 211-239.**
https://arxiv.org/abs/1004.4704
Latent homophily and contagion cannot be separated without strong assumptions. Matching on observed traits does not
fix latent similarity.
*Borrow:* the honest limitations paragraph. Hasan's audience may already have been primed toward the same stories, so
an audience-vs-non-audience gap after his mention is compatible with shared latent interest. Placebo stories (ones he
never mentioned) and pre-trend checks are the partial defence. Cite in the threats section.

## 6. Livestreamers / Twitch politics

**19. Kim, S. (2024). "Understanding political communication and political communicators on Twitch." *PLOS ONE*, 19(11), e0314429.**
https://pmc.ncbi.nlm.nih.gov/articles/PMC11602016 (arXiv 2407.05186)
The author identified 574 political Twitch streamers with the Twitch API and a classifier, topic-modelled their
streams (7 categories), and built chat user-reference networks. A few users dominate chat interaction.
*Borrow:* the only large-scale empirical paper on Twitch political streamers found in this scan. Use it for context
and the population definition.

**Gap:** this scan found **no published causal or lead-follow study of a single political streamer** (Hasan,
Destiny or similar). Wurm & Grub's DiGRA paper (https://dl.digra.org/index.php/dl/article/download/3007/2991/3050) on
"parasocial incidental politics" on Twitch came up in search, but only snippets were seen and it was not verified.
Patient Zero would be filling a real gap, and the write-up can say so carefully.

---

## Top 5 to cite and why

1. **Barberá et al. 2019 (APSR)**: the published "who leads, who follows" study using social-media time series (VAR). It is the direct analogue of the question.
2. **Russo et al. 2023 (ICWSM)**: a Reddit DiD with a matched control group. It is the closest design template for the audience vs non-audience event study.
3. **Aral, Muchnik & Sundararajan 2009 (PNAS)**: shows unmatched influence estimates are inflated 3-7x. It justifies the matched control. Pair it with **Shalizi & Thomas 2011** for the latent-homophily limitation.
4. **Leskovec, Backstrom & Kleinberg 2009 (KDD)**: the standard method for phrase-variant tracking and lag-between-peaks. It underpins "his phrasing spreads".
5. **Starbird, DiResta & DeButts (Social Media + Society)**: names the rival mechanism (audiences improvise, influencers amplify) and pairs with DiResta 2024 as the framing.

## Methods worth borrowing (concrete)

- **Story-level unit with a curated, pre-registered list** (Kennedy et al. 2022; EIP). Each story gets an incident record: X first-seen time, origin account type, Hasan first-mention timestamp, and whether he was before or after the origin.
- **Staggered-timing DiD** (Callaway & Sant'Anna 2021). Treat each story's first mention as its own event time. Estimate group-time effects or stacked 2x2 effects, show event-study leads and lags, and require flat pre-mention leads as the parallel-trends check.
- **Matched control on prior behaviour** (Russo et al. 2023; Aral et al. 2009). Match audience to non-audience users on pre-period activity volume, subreddit mix and account age, and report results with and without matching to show how sensitive they are.
- **Placebo stories** (answers Shalizi & Thomas). Use same-period stories Hasan never mentioned. An audience "uptick" on placebos estimates shared latent interest, and the treatment effect should be measured against that.
- **Dose-response** (Russo et al.). A stronger effect for heavier audience members, or for longer on-stream segments, is evidence of influence over homophily.
- **Per-story direction, not one pooled verdict** (Yang et al. 2024). Report the split of lead, follow and mutual stories, as they report it per topic.
- **Lead/lag as VAR or Granger on daily attention series** (Barberá et al. 2019) as a robustness check alongside the event study, using Hasan's daily topic minutes vs Reddit daily topic counts.
- **Phrase-variant clustering and lag between peaks** (Leskovec et al. 2009). Extract his distinctive phrasings, cluster near-duplicates, and compare when each variant first appears and peaks on Reddit before vs after his use. Pre-period occurrences mean the phrase was not his.
- **Treat origin as "earliest observed"** (Shah & Zaman; Pinto et al.). Log how many accounts and search queries each X lookup checked, and report origin confidence accordingly.
- **Short fixed event windows with abnormal activity vs an estimation baseline** (Ante 2023). Pre-register window lengths in the constants module.
