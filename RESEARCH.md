# Research note: support agent

## Choosing tools
I considered a model with tool calling, plain rules, and a mix. I built and tested only plain rules; I did not test a model.
I chose rules: free, same result every run, and the code alone decides when money moves. The cost: new wording can fool them.

## Testing
Fixed conversations that check which tools are called and which must not be.

## Prompt injection
Direct: tricks in the customer's message. Indirect: tricks hidden in data, such as an order note.
Defence: trick words go to a person, order notes are never used to decide, and every refund needs approval.

## Safety note
Stopped: ignore or disregard rules, fake SYSTEM message, fake approval, other people's orders, too much money.
Found and fixed: "Why was I refunded?" and "refund status?" had started a new refund request.
Still weak: tricks, anger or questions worded in ways my keywords do not list, especially in Hinglish.

## One number
All 28 of my test conversations pass. I wrote the rules against these cases, so unseen ones will score lower.
