# Sponsor Memo: Karry-No-Key

**Builder:** Genny Capper · **Product:** [karry-no-key.onrender.com](https://karry-no-key.onrender.com) · [Product Page](https://building-with-ai-f26.github.io/gac9718-karry-no-key/) · 14 Dec 2026

## Decision: Continue

Karry-No-Key works end to end. Sing into the watch, it names the song, and one tap plays it, saves it or shows the lyrics. It runs on its own battery with no laptop, and 12 people outside class have used it. I've also started conversations with a manufacturer in China about a custom version. One real problem is left, and I can measure it: accuracy when people sing casually or off-key. My next step is a sharper business plan: a specific ideal customer (ICP) and a go-to-market (GTM) plan.

## What I realistically need

**Where the AI is.** The only AI in Karry-No-Key is song recognition: **ACRCloud** listens to the tune you sing and matches it to a song. Claude helped me build it but isn't part of the product. My evals: 2/2 correct when I sang (Build 2), 3/4 (Build 3), but only 1/4 at Thanksgiving, when casual, off-key singers rejected 3 of 4 matches. So ACRCloud is good enough when you know the song. The fixes are around it: hide low-confidence guesses ("Not sure, try the chorus!"), add a closer mic (being soldered on), and measure the rejection rate in PostHog before and after.

**An ACRCloud partnership.** A contact at ACRCloud is keen to partner, as long as Karry-No-Key credits them and shows their logo. That's the right call for now, because building my own would need a song catalogue and licensing. Longer term I want my own recognition engine, trained on the singing Karry-No-Key collects, once usage justifies it.

**An app, with each person's own accounts.** Today everything runs on my personal accounts: every song goes through my ACRCloud account and into one shared playlist on my Spotify. Next is a phone app where everyone signs in to their own Karry-No-Key account (already built and tested), pairs their own watch, and connects their own Spotify. Song recognition stays on one Karry-No-Key business account with ACRCloud, so users never need their own. The catch: Spotify allows only 5 users on an unapproved app, and only approves businesses with 250,000+ monthly users. So the app launches with its own "My Songs" library and links out to Spotify, and adds Spotify login once we qualify or partner.

**A business plan, ICP and GTM (my biggest next step).** My ICP is too broad today ("anyone with a song stuck in their head"). Testing points to narrower groups: performing arts students (my original target), families with kids (two of my testers were children) and karaoke lovers. I'll test which group wants it most, and will pay, then build the GTM plan around them.

**Manufacturing.** Bob, the manufacturer, needs a product render and a requirements document before he can quote a unit price and minimum order. I'll send both in January.

**Fixed costs (next 3 months):**

| Item | Cost |
|---|---|
| Claude Pro (build tool) | $20/mo → $60 |
| Render Starter (always on, no 1-minute wake-up) | $7/mo → $21 |
| Supabase accounts and PostHog analytics (free tiers) | $0 |
| Custom domain | ~$15/yr |
| Spotify Premium (needed to run the Spotify app) | ~$12/mo → ~$36 |
| Apple Developer account (to publish the app) | $99/yr |
| 5 more test watches for a pilot (Waveshare, $39.35 each) | ~$200 |
| **Total** | **~$430** |

**Variable costs per user:** ACRCloud charges per recognition and quotes per customer. I estimate **~$0.01 per sing** (no-match results count as half), which a partnership could lower. A user doing ~20 sings a month costs **~$0.20/month**; hosting and database round to $0. Licensed lyrics (needed before launch) will be a per-view quote from Musixmatch or LyricFind. The big unknown is the **hardware cost per watch**, which depends on the manufacturer's quote.

## Domain expertise, and meetings I'd love your help with

1. **A hardware/wearables founder or product lead** who has shipped a consumer device, for design for manufacture, mic placement, battery life, FCC/CE certification and a realistic unit cost.
2. **A music licensing contact** at Musixmatch, LyricFind or a label, to price licensed lyrics and find a faster route to Spotify (or Apple Music) access for the app.
3. **Someone who has launched a consumer app**, to help with the App Store launch: review, privacy rules, and pairing a watch with a phone.
4. **Shopify and e-commerce support.** I want to sell accessories for the watch in the app, which users can unlock with the Karry Points they earn from games and karaoke. Taking payments and storing orders raises the stakes, so I'll also need a proper check of the security and safety side before it goes live.

## How I'll know whether to keep going (by mid-March)

- Wrong matches rejected **under 30% of the time** with the confidence fix and the new mic (today it's 75% for casual singers).
- A clear ICP: a **20-person pilot** in one group, with at least half using it weekly.
- A manufacturer quote with a unit cost that fits a retail price people say they'd pay.

If accuracy on casual singing can't get there, I'd pause the hardware and keep the website and games running.
