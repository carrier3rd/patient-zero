# Patient Zero - literature scan (verified 2026-12-13)

Question: do influencers/streamers LEAD or FOLLOW the narratives they amplify, and how has that been measured?
19 sources, each re-opened and checked against the text that could actually be read.

**Marks:** [verified: full text] = the paper itself was read for these claims. [verified: abstract] = abstract or
publisher/repository record only. [partly verified] = some claims confirmed, others not (said in the entry).
Bibliographic details were checked against Crossref.

## Corrections made

1. **#5 Starbird et al.:** year is **2023** (*Social Media + Society* 9(2), April-June 2023; doi:10.1177/20563051231177943). Wording aligned to the paper's "cultivation and improvisation".
2. **#7:** first author is **Yi (Jasmine) Wang**, not Yang (Crossref, DOAJ; the URI repository's citation line says "Yang" but its author list says Wang). Cite as Wang et al. 2024.
3. **#8 Ante 2023:** the "+8% at 5 min, ~17% at 60 min" Dogecoin figures are from the **2021 six-event working paper** (author's blog), not confirmed for the published article (47 events, paywalled).
4. **#9 Russo et al.:** matching covariates were not "prior activity, subreddit mix, account age" (real list in the entry); outcomes are toxicity and engagement with similar subreddits, not "activity"; ~70k is the pool, the matched sample is 1,478 pairs.
5. **#1 DiResta:** hyphenated quote "influencer-algorithm-crowd" not found (sources say "influencers, algorithms, and crowds"); the "make it trend" line was not checked in the book.
6. **#2 Long Fuse:** authors are the four partner organisations; "about 300 pages" not verified; wording tightened.
7. **#14 Shah & Zaman:** journal details added; "bounded" detection probability replaced by the abstract's statement.
8. **#13 NetInf:** "mass media influences most blogs" softened to the abstract's wording; TKDD details added.
9. **Top 5, Aral:** "inflated 3-7x" replaced by the paper's "300-700%".
10. **Gap paragraph:** the DiGRA paper is Wurm, Grub & Wimmer, DiGRA 2026, an interview study.
11. **URLs:** #10's AAAI page blocks automated readers (DOI given); the SIO page for #5 returned 403 and is dropped; DOI links added.
12. Flagged items that checked out unchanged: Barberá 2019, Callaway & Sant'Anna 2021, Kim 2024, Russo venue/pages, Krohn "about 10%".

---

## 1. Influencer-crowd dynamics (DiResta, SIO/EIP, "repeat spreaders")

**1. DiResta, R. (2024). *Invisible Rulers: The People Who Turn Lies into Reality*. PublicAffairs.** [partly verified]
https://www.hachettebookgroup.com/titles/renee-diresta/invisible-rulers/9781541703377/ (review: https://justsecurity.org/99180/book-review-invisible-rulers)
A synthesis, not an empirical paper. Verified: title, publisher, on sale 11 June 2024; the publisher blurb has
"bespoke realities"; the Just Security review (Barrett, 3 Sept 2024) describes "influencers, algorithms, and crowds"
and names anti-vax activism, election denialism and "great replacement theory". Not verified: the book text. "If you
make it trend, you make it true" is attributed to her in an interview
(https://depthperception.longlead.com/p/renee-diresta-interview-invisible-rulers-long-shadow-podcast); get a page
number before quoting it.
*Borrow:* the framing. Influencers and crowds co-produce narratives, so "lead vs follow" is a question you can test,
not something to assume. Cite it as the motivating frame. Do not cite it as evidence.

**2. Center for an Informed Public, Digital Forensic Research Lab, Graphika, & Stanford Internet Observatory (2021). *The Long Fuse: Misinformation and the 2020 Election*. Stanford Digital Repository: Election Integrity Partnership. v1.3.0.** [partly verified]
https://purl.stanford.edu/tr171zs0069 (summaries: https://www.eipartnership.net/report , https://www.atlanticcouncil.org/in-depth-research-reports/the-long-fuse-eip-report/)
Verified from the repository record and the two summaries (report PDF not read): built on "tickets" (72% of those
processed related to delegitimisation); the "primary repeat spreaders" were verified accounts of partisan media,
influencers and political figures, who "amplified the majority of the investigated incidents" across multiple
platforms. Not verified: the page count ("about 300") and "often amplified each other".
*Borrow:* the incident-ticket idea, meaning one logged record per story with first-seen time, source accounts and
amplifiers. That is close to Patient Zero's X origin lookups. Cite for the term "repeat spreader".

**3. Election Integrity Partnership (29 Oct 2020). "Repeat Offenders: Voting Misinformation on Twitter in the 2020 United States Election."** [verified: full text]
https://www.eipartnership.net/2020/repeat-offenders
A pre-election analysis of tweets about 43 incidents. "A relatively small number of verified, domestic Twitter
accounts" kept sharing voting misinformation (35 original posters drew over half of retweets). Many claims came from
hyper-partisan outlets; Gateway Pundit and Breitbart were cited in 21 and 19 of the 43 incidents.
*Borrow:* the "sourced from" step. The influencer was usually not the origin but a high-reach amplifier of upstream
outlets. That is the "follow" hypothesis in concrete form.

**4. Kennedy, I., Wack, M., Beers, A., Schafer, J. S., Garcia-Camargo, I., Spiro, E. S., & Starbird, K. (2022). "Repeat Spreaders and Election Delegitimization: A Comprehensive Dataset of Misinformation Tweets from the 2020 U.S. Election." *Journal of Quantitative Description: Digital Media*, 2. doi:10.51685/jqd.2022.013** [verified: abstract]
https://doi.org/10.51685/jqd.2022.013 (CIP summary: https://www.cip.uw.edu/2022/06/13/repeat-spreaders-election-delegitimization-2020-paper)
Tweets linked to 456 misinformation stories (reports from Sep-Nov 2020; tweets collected 1 Sep - 15 Dec 2020). 307
of the stories sowed doubt in the election. "All but two" of the top 100 repeat spreaders supported Trump. The network-mapping detail was not checked.
*Borrow:* a story-level unit of analysis with a curated story list. This is the closest published template for
Patient Zero's story set. Cite for method.

**5. Starbird, K., DiResta, R., & DeButts, M. (2023). "Influence and Improvisation: Participatory Disinformation during the 2020 US Election." *Social Media + Society*, 9(2), 1-17. doi:10.1177/20563051231177943** [verified: full text]
https://doi.org/10.1177/20563051231177943 (open PDF: https://par.nsf.gov/servlets/purl/10428073)
Three case studies of voter-fraud claims (Sonoma Ballots, SharpieGate, MaidenGate), "interpretive, mixed method",
Twitter-centred. Finding: "both top-down and bottom-up dynamics", which the authors call "cultivation and
improvisation". Elites set the expectation of fraud, audiences supplied "evidence", and influencers passed it up.
*Borrow:* the main competing hypothesis. "Audience leads, influencer amplifies" is a named, published mechanism, so
H-follow needs it as an explicit alternative. Starbird, Arif & Wilson (2019), "Disinformation as Collaborative Work",
*Proc. ACM Hum.-Comput. Interact.* 3(CSCW), doi:10.1145/3359229
(https://faculty.washington.edu/kstarbi/Disinformation-as-Collaborative-Work-Authors-Version.pdf), is its precursor
[verified: abstract].

## 2. Agenda-setting: "who leads whom" with time series

**6. Barberá, P., Casas, A., Nagler, J., Egan, P. J., Bonneau, R., Jost, J. T., & Tucker, J. A. (2019). "Who Leads? Who Follows? Measuring Issue Attention and Agenda Setting by Legislators and the Mass Public Using Social Media Data." *American Political Science Review*, 113(4), 883-901. doi:10.1017/S0003055419000352** [verified: full text]
https://pmc.ncbi.nlm.nih.gov/articles/PMC7672368 (open access)
The authors topic-modelled (LDA; 46 political issues) tweets from members of the 113th Congress and from public
groups (party supporters, an attentive public, a general sample), then ran vector autoregression (VAR) with impulse
responses on daily topic-attention series. Legislators "are more likely to follow, than
to lead", and respond most to their own party's supporters. This holds after controlling for media (36 outlets).
*Borrow:* the closest published analogue to the title question. It supplies the VAR/impulse-response framing and the
habit of comparing leader-follower results against several publics. **Top cite.**

**7. Wang, Y. (J.), Wang, X., Zhang, J. (M.), Shi, M., & Wanta, W. (2024). "Tracking attention about COVID-19 vaccines on twitter and newspapers: A dynamic agenda-setting approach." *Telematics and Informatics Reports*, 13, 100122. doi:10.1016/j.teler.2024.100122** [verified: abstract]
https://doi.org/10.1016/j.teler.2024.100122 (repository copy: https://digitalcommons.uri.edu/jor_facpubs/8)
US tweets vs NYT/Washington Post headlines (Jan 2020 - Apr 2021). LDA with 13 topics, then
Granger tests on topic-size and sentiment series. Direction varied by topic: 4 ran tweets to news, 4 ran news to
tweets, and 5 ran both ways. Salience transferred more strongly than valence. Article body not read.
*Borrow:* the warning that direction is topic-specific. Report lead/follow per story or story type, not just one
pooled verdict.

## 3. Event-study and difference-in-differences designs for influencer effects

**8. Ante, L. (2023). "How Elon Musk's Twitter activity moves cryptocurrency markets." *Technological Forecasting and Social Change*, 186(Part A), 122112. doi:10.1016/j.techfore.2022.122112** [partly verified]
https://doi.org/10.1016/j.techfore.2022.122112 (abstract: https://ideas.repec.org/a/eee/tefoso/v186y2023ipas0040162522006333.html)
Verified from the abstract: an event study of 47 crypto-related Twitter events finds significant positive abnormal
returns and trading volume; price effects are significant only for Dogecoin tweets, not Bitcoin. Not verified: the
article body (paywalled), including window lengths. The Dogecoin figures in the earlier scan (8.16% at five minutes,
peaking at 17.31% at sixty) are for one tweet in the 2021 six-event working paper, per the author's blog
(https://blogs.law.ox.ac.uk/business-law-blog/blog/2021/04/musk-effect-cryptocurrency-markets), not the 2023 article.
*Borrow:* the event-study machinery. That means a fixed pre-registered window, abnormal activity against an
estimation-window baseline, and reporting each event plus the average. Also useful as a comparison: one person's
mention can measurably move an audience.

**9. Russo, G., Verginer, L., Horta Ribeiro, M., & Casiraghi, G. (2023). "Spillover of Antisocial Behavior from Fringe Platforms: The Unintended Consequences of Community Banning." *ICWSM* 17(1), 742-753. doi:10.1609/icwsm.v17i1.22184** [verified: full text]
https://arxiv.org/abs/2209.09803
Pool: 69,970 users of three banned subreddits (r/The_Donald, r/GenderCritical, r/Incels). The 1,478 also active on
the fringe successor sites (exact username match) were each paired with a Reddit-only member by propensity-score
matching, then compared by difference-in-differences, 18 weeks before and after the ban. Matching covariates:
participation in the banned subreddit, generality (activity diversity), first-post time, toxicity, anger/anxiety
words, k-core and eigenvector centrality. Fringe participation raised toxicity and engagement with subreddits similar
to the banned one. The effect "intensifies with time and exposure" (exposure test: r/The_Donald only).
*Borrow:* the closest template for Patient Zero's Reddit design (treated audience vs a matched non-audience, before
and after). Use its covariate families (prior participation, breadth of activity, tenure, prior outcome level) and
its dose-response check. Its controls are other members of the same community, not outsiders.
**Top cite.**

**10. Krohn, R., & Weninger, T. (2022). "Subreddit Links Drive Community Creation and User Engagement on Reddit." *ICWSM* 16(1), 536-547. doi:10.1609/icwsm.v16i1.19313** [verified: full text]
https://doi.org/10.1609/icwsm.v16i1.19313 (readable copy: https://arxiv.org/abs/2203.10155)
Observational analysis plus natural experiments across Reddit's history. Links "substantially drive activity in the
referenced subreddit" and are also often made in response to high activity there. 10.09% of all subreddits were
created within one week after a link to the not-yet-created subreddit (16.60% with no time limit).
*Borrow:* evidence that a single cross-community mention has a measurable Reddit effect, plus their natural-experiment
timing logic. It is also a threat to plan for. A Reddit post *linking* a Hasan clip is a separate exposure channel
from the stream itself.

**11. Callaway, B., & Sant'Anna, P. H. C. (2021). "Difference-in-Differences with Multiple Time Periods." *Journal of Econometrics*, 225(2), 200-230. doi:10.1016/j.jeconom.2020.12.001** [verified: abstract]
https://arxiv.org/abs/1803.09015 (R package `did`: https://cran.r-project.org/web/packages/did/vignettes/multi-period-did.html)
Covers DiD with several periods, "variation in treatment timing" (staggered adoption) and parallel trends that hold
only after conditioning on covariates, and proposes aggregation schemes. The group-time effect, the event-study
aggregation and the "substantial drawbacks to using TWFE" (two-way fixed effects) were confirmed in the authors'
package vignette, not in the paper body.
*Borrow:* each story's "first mention" happens at a different time, so Patient Zero is a staggered design. Use a
group-time estimator, or stack the stories so each is its own clean 2x2, rather than pooled two-way fixed effects.
**Top cite for method.**

## 4. Phrase/meme tracking, cascades and source identification

**12. Leskovec, J., Backstrom, L., & Kleinberg, J. (2009). "Meme-tracking and the dynamics of the news cycle." *KDD '09*, 497-506. doi:10.1145/1557019.1557077** [verified: full text]
https://doi.org/10.1145/1557019.1557077 (open PDF: https://www.cs.cmu.edu/~jure/pubs/quotes-kdd09.pdf ; slides: https://www.cs.cmu.edu/~jure/pubs/quotes-kdd09_slides.pdf)
The authors clustered variants of short quoted phrases across 90 million news and blog articles from the last three
months of the 2008 US election. There is "a typical lag of 2.5 hours" between the news-media peak and the blog peak
for a phrase. By their heuristic, about 3.5% of phrases moved from blogs to news.
*Borrow:* the phrase-variant clustering (graph of near-duplicate phrases) and the lag-between-peaks measure. Both
apply directly to "his phrasing spreads". **Top cite.**

**13. Gomez-Rodriguez, M., Leskovec, J., & Krause, A. (2010/2012). "Inferring Networks of Diffusion and Influence." *KDD '10*; *ACM TKDD* 5(4), 2012. doi:10.1145/2086737.2086741** [verified: abstract]
https://arxiv.org/abs/1006.0234 (code: https://snap.stanford.edu/netinf/)
NetInf infers who-copies-whom edges from infection times alone, without seeing links. On 170 million blog and news
articles over one year (MemeTracker data) it finds a "core-periphery structure" in which a small set of core media
sites diffuse information to the rest of the Web.
*Borrow:* the idea that "who leads" can be inferred from repeated timing across many stories. It is a possible later
extension. Optional for now.

**14. Shah, D., & Zaman, T. (2011). "Rumors in a Network: Who's the Culprit?" *IEEE Transactions on Information Theory*, 57(8), 5163-5181. doi:10.1109/TIT.2011.2158885** [verified: abstract]
https://arxiv.org/abs/0909.4370
Introduces "rumor centrality", a maximum-likelihood source estimator for a class of graphs under an epidemic spread
model (the arXiv abstract says "a variant of the popular SIR model"). On trees that grow faster than a line the
estimator has "non-trivial detection probability"; on trees that grow like a line it goes to 0 as the network grows.
*Borrow:* the formal "patient zero" literature, and its caution that even ideal source detection is probabilistic.
Treat X origin lookups as "earliest observed", not "true source".

**15. Pinto, P. C., Thiran, P., & Vetterli, M. (2012). "Locating the Source of Diffusion in Large-Scale Networks." *Physical Review Letters*, 109, 068702. doi:10.1103/PhysRevLett.109.068702** [verified: abstract]
https://arxiv.org/abs/1208.2534
The authors estimate a source from measurements at "sparsely-placed observers". Accuracy depends on network
structure, "the density of observers, and the number of observed cascades".
*Borrow:* a frame for the X lookups. A handful of manually checked accounts act as "sparse observers", so say plainly
that origin accuracy is limited by observer coverage.

**16. Bakshy, E., Hofman, J. M., Mason, W. A., & Watts, D. J. (2011). "Everyone's an Influencer: Quantifying Influence on Twitter." *WSDM '11*, 65-74. doi:10.1145/1935826.1935845** [verified: abstract]
https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/b_h_m_w_WSDM_11.pdf
74 million diffusion events from 1.6M Twitter users over two months in 2009. The largest cascades tend to come from
users who were influential before and have many followers, but predictions of which user or URL will cascade are
"relatively unreliable".
*Borrow:* a caution against cherry-picking stories. Pre-register the story list, because single high-profile
cascades are noisy.

## 5. Homophily vs influence (the core threat)

**17. Aral, S., Muchnik, L., & Sundararajan, A. (2009). "Distinguishing influence-based contagion from homophily-driven diffusion in dynamic networks." *PNAS*, 106(51), 21544-21549. doi:10.1073/pnas.0908800106** [verified: abstract]
https://pmc.ncbi.nlm.nih.gov/articles/PMC2799846/ (MIT: https://dspace.mit.edu/handle/1721.1/61390)
Dynamic matched-sample estimation on a 27.4M-user instant-messaging network (adoption of a mobile service app).
Previous methods "overestimate peer influence ... by 300-700%", and homophily explains more than 50% of the
perceived contagion. Both numbers are in the abstract, for one product on one network.
*Borrow:* the justification for the matched non-audience comparison, and the expected size of bias if matching is
skipped. **Top cite.**

**18. Shalizi, C. R., & Thomas, A. C. (2011). "Homophily and Contagion Are Generically Confounded in Observational Social Network Studies." *Sociological Methods & Research*, 40(2), 211-239. doi:10.1177/0049124111404820** [verified: abstract]
https://arxiv.org/abs/1004.4704
Homophily, contagion and individual covariate effects are "generically" confounded. Separating them "requires strong
assumptions" about the model or the adequacy of the covariates. That matching on observed traits cannot fix latent
similarity is the standard reading of this; the body was not read.
*Borrow:* the honest limitations paragraph. Hasan's audience may already have been primed toward the same stories, so
an audience-vs-non-audience gap after his mention is compatible with shared latent interest. Placebo stories (ones he
never mentioned) and pre-trend checks are the partial defence. Cite in the threats section.

## 6. Livestreamers / Twitch politics

**19. Kim, S. (2024). "Understanding political communication and political communicators on Twitch." *PLOS ONE*, 19(11), e0314429. doi:10.1371/journal.pone.0314429** [verified: full text]
https://pmc.ncbi.nlm.nih.gov/articles/PMC11602016 (arXiv 2407.05186)
Single author. Identified 574 political Twitch streamers with the Twitch API and a supervised classifier,
topic-modelled their streams (seven broad categories), and built chat user-reference networks. "A small number of users dominate the communication network."
*Borrow:* the only large-scale empirical paper on Twitch political streamers found in this scan. Use it for context
and the population definition.

**Gap:** this scan found **no published causal or lead-follow study of a single political streamer** (Hasan,
Destiny or similar). The verification pass did not re-search this. Wurm, Grub &
Wimmer, "Parasocial Incidental Politics: How Twitch Users Navigate Political Content and Misinformation in
Livestreaming Environments" (*Proceedings of DiGRA 2026*, extended abstract;
https://dl.digra.org/index.php/dl/article/download/3007/2991/3050) exists and is an interview study (60 Twitch users
aged 16-29), not a lead-follow study [verified: abstract].

---

## Top 5 to cite and why

1. **Barberá et al. 2019 (APSR)**: the published "who leads, who follows" study using social-media time series (VAR). It is the direct analogue of the question.
2. **Russo et al. 2023 (ICWSM)**: a Reddit DiD with a propensity-matched control group. It is the closest design template for the audience vs non-audience event study.
3. **Aral, Muchnik & Sundararajan 2009 (PNAS)**: reports that earlier methods overestimated peer influence by 300-700% in its network. It justifies the matched control. Pair it with **Shalizi & Thomas 2011** for the latent-homophily limitation.
4. **Leskovec, Backstrom & Kleinberg 2009 (KDD)**: the standard method for phrase-variant tracking and lag-between-peaks. It underpins "his phrasing spreads".
5. **Starbird, DiResta & DeButts 2023 (Social Media + Society)**: names the rival mechanism (elites cultivate, audiences improvise, influencers amplify) and pairs with DiResta 2024 as the framing.

## Methods worth borrowing (concrete)

- **Story-level unit with a curated, pre-registered list** (Kennedy et al. 2022; EIP). Each story gets an incident record: X first-seen time, origin account type, Hasan first-mention timestamp, and whether he was before or after the origin.
- **Staggered-timing DiD** (Callaway & Sant'Anna 2021). Treat each story's first mention as its own event time. Estimate group-time effects or stacked 2x2 effects, show event-study leads and lags, and require flat pre-mention leads as the parallel-trends check.
- **Matched control on prior behaviour** (Russo et al. 2023; Aral et al. 2009). Match audience to non-audience users on pre-period participation, breadth of activity, tenure and the pre-period level of the outcome, and report results with and without matching to show how sensitive they are.
- **Placebo stories** (answers Shalizi & Thomas). Use same-period stories Hasan never mentioned. An audience "uptick" on placebos estimates shared latent interest, and the treatment effect should be measured against that.
- **Dose-response** (Russo et al.). A stronger effect for heavier audience members, or for longer on-stream segments, is evidence of influence over homophily.
- **Per-story direction, not one pooled verdict** (Wang et al. 2024). Report the split of lead, follow and mutual stories, as they report it per topic.
- **Lead/lag as VAR or Granger on daily attention series** (Barberá et al. 2019) as a robustness check alongside the event study, using Hasan's daily topic minutes vs Reddit daily topic counts.
- **Phrase-variant clustering and lag between peaks** (Leskovec et al. 2009). Extract his distinctive phrasings, cluster near-duplicates, and compare when each variant first appears and peaks on Reddit before vs after his use. Pre-period occurrences mean the phrase was not his.
- **Treat origin as "earliest observed"** (Shah & Zaman; Pinto et al.). Log how many accounts and search queries each X lookup checked, and report origin confidence accordingly.
- **Short fixed event windows with abnormal activity vs an estimation baseline** (Ante 2023). Pre-register window lengths in the constants module.
