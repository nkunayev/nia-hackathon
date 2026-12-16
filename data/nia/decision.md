01M9XWARV583YJ8DFZSV5JT3RE
Why does NIA verify buyer and builder roles?
The first three-note trial retrieved all three sources but produced no valid action. Reversing the roles could direct a private follow-up to the wrong person. We replaced generic need and offer fields with buyer_problem and builder_capability, checked the recipient and added a regression test.

Entire checkpoint explain --full
Gemini sometimes reversed the buyer and builder, and the validator rejected the result. I’ll make the two roles explicit and use graph context to rank passages, keeping the generated graph prompt out of Gemini’s evidence.
