# Keep the buyer and builder roles fixed

In the first real three-note run in `nia_check1_life`, both the save and a
fresh generic question returned three source IDs but zero validated actions.
In a diagnostic run Gemini put the builder’s request for a test in the
“need” slot and the buyer’s situation in “offer”. That reverses who should
receive a private heads-up. Dropping the recipient check would have hidden it.

We replaced the ambiguous fields with buyer_problem and builder_capability
for both kinds of opportunity. The recipient changes by kind. The buyer and
builder evidence never swap. Graph context ranks the retrieved sources,
while only separately retrieved CHUNKS can supply quotes. This costs a
second local lookup. Graph context actually contained both initial passages,
but its rendered prompt can echo the question. A question cannot prove itself.

The revised live diagnostic produced both pairs with the intended roles.
The offline tests reject reversed recipients, missing sources and echoed
questions. The independent live test tries an unrelated inventory match.

## Keep quoted promises intact

The first browser correction paused the correct task but also hid the
unaffected demo. In a live diagnostic the model expanded the first name in
the promise to the full name. The longer quote was absent from the source.
We now extract the original promise sentence directly from the retrieved
recipient passage. The model cannot supply a replacement date. After the
fix the browser showed one open demo and one paused lead, including after
a new conversation. A regression test covers both the name expansion and
a fabricated deadline.

The same issue recurred in a direct question about the portfolio and the
earlier promise. In two diagnostics Gemini inserted the builder's surname
into a first-name-only quote. Exact validation correctly dropped it, leaving
the user with only half the answer. Each retrieved note now has numbered
sentences. Gemini selects a source ID and sentence number and the server
copies the text. The original failing workspace then returned the portfolio
and the unaltered promise with zero writes. The live test checks both.

## Decide whom to contact across 100 conversations

In the first large run, sending the entire roster to the model produced
a weak founder-to-founder pairing. Both founders wanted customers. Neither
had the buyer need. We kept broad retrieval and narrowed the comparison.
For a time budget, start with the earliest dated commitments and use each
note to retrieve related conversations. A new observation instead becomes
the focus. An explicit profile search requires that person in every result.
Number the selected sentences and let Gemini propose pairs. Check the IDs,
roles, permission state and dates before returning actions.

One live half-hour plan retrieved all 100 contacts and compared 27 sources.
The tradeoff is recall. A useful person outside that shortlist can be missed.
The UI reports both counts, and a different question runs a fresh search.

The same founder wanted both funding and a clinic pilot. A live profile
query attached the clinic promise to the investor lead, even after we
asked the model to select the applicable commitments. Conditional promises
now also need a matching term in the other note. A fresh run preserved the
investor lead without the clinic obligation. This conservative English
check can miss paraphrases. The evidence remains available to the user.
See [the regression test](tests/test_network.py) and checkpoint
`01M9Y0H1PKJK2F7V2J8CRNK2S9`.
