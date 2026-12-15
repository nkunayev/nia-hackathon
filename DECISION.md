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
