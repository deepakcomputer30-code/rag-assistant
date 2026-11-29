"""Simple evaluation: edit `tests` with questions from YOUR document."""
from rag import answer

tests = [
    # Questions whose answers ARE in your PDF: expect the keyword in the reply
    {"q": "What is the deadline for X?", "keyword": "30 June"},
    {"q": "Who is eligible for Y?", "keyword": "students"},
    # add 20-30 more
]

# Questions NOT in your PDF: the assistant should refuse, not make things up
not_in_doc = [
    "What is the capital of Mars?",
    "Who won the 2030 football world cup?",
]

correct = 0
for t in tests:
    reply, _ = answer(t["q"])
    ok = t["keyword"].lower() in reply.lower()
    correct += ok
    print(("PASS" if ok else "FAIL"), "|", t["q"])
print(f"\nAnswer accuracy: {correct}/{len(tests)} = {correct / max(len(tests), 1):.0%}")

refused = 0
for q in not_in_doc:
    reply, _ = answer(q)
    ok = "not find" in reply.lower() or "could not" in reply.lower() or "couldn't" in reply.lower()
    refused += ok
    print(("PASS" if ok else "FAIL"), "| (should refuse) |", q)
print(f"Refusal rate: {refused}/{len(not_in_doc)}")
