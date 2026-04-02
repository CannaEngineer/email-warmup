import random

SUBJECTS = [
    "Checking in", "Quick hello", "Touching base", "Hope you're well",
    "Just wanted to say hi", "Catching up", "Following up",
    "A quick note", "Saying hello", "Friendly check-in",
    "How's it going?", "Hope all is well", "Just checking in",
    "Wanted to reach out", "Dropping a line", "A brief hello",
    "Quick update", "Keeping in touch", "Thinking of you",
    "A note from me", "Just a quick message", "Reaching out",
    "Sending a hello", "Staying connected", "Brief note",
    "A friendly reminder", "Circling back", "Popping in to say hi",
    "A warm hello", "Just a heads up", "Quick thought",
    "Staying in touch", "A little note", "Brief check-in",
    "Hello from my end", "Waving hello", "Just saying",
    "A short message", "Hope your week is good", "Friendly note",
    "Keeping lines open", "Quick ping", "A small hello",
    "Warm wishes", "Dropping by to say hi", "Just a message",
    "A gentle hello", "Thought I'd reach out", "Quick line",
    "Short and sweet hello", "Hey there", "Brief hello",
    "Simple hello", "Just a note", "Saying hey",
    "Dropping in", "Hello!", "Quick check-in",
    "Friendly hello", "A simple note", "Short note",
]

BODIES = [
    "Hope this finds you well. Just wanted to drop a quick note to say hello.",
    "Reaching out to say hi — hope things are going well on your end.",
    "Just a quick message to check in. Hope you're having a great week.",
    "Wanted to send a quick hello. Hope everything is going smoothly.",
    "Just touching base — hope you're doing well.",
    "A brief note to say hi and hope your week is treating you well.",
    "Sending a quick hello your way. Hope all is good.",
    "Just checking in to see how things are going. Hope you're well.",
    "Dropping a quick line to say hello. Take care.",
    "A friendly hello from my end — hope things are great.",
    "Just wanted to reach out and say hi. Hope you're having a good one.",
    "Quick note to check in — hope everything's going smoothly.",
    "Saying hello and hoping your week is off to a great start.",
    "Just a little message to say I'm thinking of you. Hope all is well.",
    "Reaching out briefly to say hi. Hope your day is going great.",
    "Sending warm wishes your way. Just wanted to check in.",
    "A quick hello to brighten your day — hope things are well.",
    "Just popping in to say hi. Hope you're doing great.",
    "Touching base with a friendly hello. Hope the week is treating you well.",
    "Quick message to say hello — hope everything is going well.",
    "Just a short note to check in and say hi. Take care of yourself.",
    "Dropping a line to say hello. Hope all is going well your way.",
    "A small note from me to you — hope you're having a wonderful day.",
    "Just wanted to say hi and check in. Hope things are going great.",
    "Sending a quick friendly hello. Hope your week is a good one.",
    "Brief check-in from my end — hope you're doing well.",
    "Just reaching out to say hello and hope everything's great.",
    "A quick hi from me — hope your day is going smoothly.",
    "Saying hello and hoping things are good on your end.",
    "Just a note to say hi — hope you're having a fantastic week.",
    "Quick hello from my side. Hope all is well.",
    "Dropping in to say hi — hope you're doing great.",
    "A friendly check-in from me. Hope things are going well.",
    "Just wanted to say hello. Hope your week is off to a great start.",
    "Sending a quick hello your way — hope everything is good.",
    "Brief hello from my end. Hope you're having a good week.",
    "Just a quick message to say hi and hope things are well.",
    "Reaching out to say hello — hope all is going great.",
    "A short hello from me. Hope your day is going smoothly.",
    "Just checking in — hope everything's going well on your end.",
    "Quick hello — hope you're having a great day.",
    "Saying hi and hoping all is well. Take care.",
    "A little hello from me to you. Hope the week is good.",
    "Just dropping by to say hi — hope things are going great.",
    "Sending a warm hello. Hope your week is treating you well.",
    "Just a quick line to say hi and check in.",
    "Brief message to say hello and hope all is well.",
    "Reaching out with a friendly hello. Hope you're doing great.",
    "A quick note to say hi — hope everything is going smoothly.",
    "Just wanted to check in and say hello. Hope you're well.",
    "Dropping a quick hello your way. Hope things are great.",
    "A short check-in from my end — hope you're having a good week.",
    "Just saying hi and hoping everything is going well.",
    "Quick hello to check in — hope your day is great.",
    "A brief hello from me. Hope all is going well.",
    "Just a note to say hi and hope things are good.",
    "Sending a quick hello — hope your week is going great.",
    "Brief hello from my side. Hope everything is going smoothly.",
    "Just checking in to say hi — hope you're doing well.",
    "A small hello and check-in from my end. Take care.",
    "Quick message to say hello and hope all is great.",
]


def get_email() -> tuple[str, str]:
    return random.choice(SUBJECTS), random.choice(BODIES)


def get_batch(count: int) -> list[tuple[str, str]]:
    pairs = [(s, b) for s in SUBJECTS for b in BODIES]
    selected = random.sample(pairs, min(count, len(pairs)))
    # If count > pool size, fill remainder with random picks
    while len(selected) < count:
        selected.append(get_email())
    return selected
