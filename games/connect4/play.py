"""Connect Four played through GitHub issues.

Issue titles:
  connect4|drop|<1-7>   drop a disc in a column
  connect4|new          start a new game (only when the current one is over)

Env: ISSUE_TITLE, ISSUE_USER, REPO (owner/name), README (path), STATE (path)
Writes the reply for the issue comment to RESULT (path).
"""
import json
import os
import sys
import urllib.parse

ROWS, COLS = 6, 7
EMPTY, GREEN, GOLD = ".", "G", "Y"
DISC = {EMPTY: "⬛", GREEN: "🟩", GOLD: "🟨"}
NAME = {GREEN: "Green 🟩", GOLD: "Gold 🟨"}
START, END = "<!-- CONNECT4:START -->", "<!-- CONNECT4:END -->"


def new_state():
    return {"board": [EMPTY * COLS for _ in range(ROWS)], "turn": GREEN,
            "winner": None, "moves": [], "players": {}}


def drop(board, col, disc):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r] = board[r][:col] + disc + board[r][col + 1:]
            return r
    return None


def wins(board, r, c, disc):
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        count = 1
        for sign in (1, -1):
            rr, cc = r + dr * sign, c + dc * sign
            while 0 <= rr < ROWS and 0 <= cc < COLS and board[rr][cc] == disc:
                count += 1
                rr, cc = rr + dr * sign, cc + dc * sign
        if count >= 4:
            return True
    return False


def issue_link(repo, title, text):
    body = "Just click **Submit new issue**. Don't change the title.\n\nGame bot will make your move in about a minute."
    q = urllib.parse.urlencode({"title": title, "body": body})
    return f"[{text}](https://github.com/{repo}/issues/new?{q})"


def render(state, repo):
    board = state["board"]
    lines = []
    if state["winner"] == "draw":
        lines.append("**It's a draw!** 🤝 " + issue_link(repo, "connect4|new", "Start a new game"))
    elif state["winner"]:
        lines.append(f"**{NAME[state['winner']]} wins!** 🏆 " + issue_link(repo, "connect4|new", "Start a new game"))
    else:
        lines.append(f"**Turn:** {NAME[state['turn']]} &nbsp;·&nbsp; click a column number to drop a block")
    lines.append("")
    header = []
    for c in range(COLS):
        full = board[0][c] != EMPTY
        if state["winner"] or full:
            header.append(f"**{c + 1}**")
        else:
            header.append(issue_link(repo, f"connect4|drop|{c + 1}", f"**{c + 1}**"))
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + ":-:|" * COLS)
    for row in board:
        lines.append("| " + " | ".join(DISC[x] for x in row) + " |")
    lines.append("")
    recent = state["moves"][-5:][::-1]
    if recent:
        lines.append("**Last moves**")
        lines.append("")
        lines.append("| Player | Disc | Column |")
        lines.append("|:--|:-:|:-:|")
        for m in recent:
            lines.append(f"| [@{m['user']}](https://github.com/{m['user']}) | {DISC[m['disc']]} | {m['col']} |")
        lines.append("")
    top = sorted(state["players"].items(), key=lambda kv: -kv[1])[:5]
    if top:
        lines.append("**Top players:** " + " · ".join(f"[@{u}](https://github.com/{u}) ({n})" for u, n in top))
    return "\n".join(lines)


def main():
    title = os.environ["ISSUE_TITLE"].strip().lower()
    user = os.environ["ISSUE_USER"]
    repo = os.environ["REPO"]
    readme_path = os.environ.get("README", "README.md")
    state_path = os.environ.get("STATE", "games/connect4/state.json")
    result_path = os.environ.get("RESULT", "result.md")

    try:
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    except FileNotFoundError:
        state = new_state()

    parts = title.split("|")
    ok = False
    if parts == ["connect4", "new"]:
        if state["winner"] or not state["moves"]:
            players = state["players"]
            state = new_state()
            state["players"] = players
            msg, ok = "New game started. Green 🟩 goes first.", True
        else:
            msg = "A game is still in progress. Finish it first!"
    elif len(parts) == 3 and parts[:2] == ["connect4", "drop"] and parts[2].isdigit() and 1 <= int(parts[2]) <= COLS:
        col = int(parts[2]) - 1
        disc = state["turn"]
        if state["winner"]:
            msg = "This game is over. Open a `connect4|new` issue to start another."
        else:
            r = drop(state["board"], col, disc)
            if r is None:
                msg = f"Column {col + 1} is full. Pick another one."
            else:
                ok = True
                state["moves"].append({"user": user, "disc": disc, "col": col + 1})
                state["players"][user] = state["players"].get(user, 0) + 1
                if wins(state["board"], r, col, disc):
                    state["winner"] = disc
                    msg = f"{NAME[disc]} dropped a block in column {col + 1} and **won the game!** 🏆"
                elif all(state["board"][0][c] != EMPTY for c in range(COLS)):
                    state["winner"] = "draw"
                    msg = "Board is full. It's a draw!"
                else:
                    state["turn"] = GOLD if disc == GREEN else GREEN
                    msg = f"{NAME[disc]} dropped a block in column {col + 1}. Now it's {NAME[state['turn']]}'s turn."
    else:
        msg = "I don't understand that move. Use the links on the profile README."

    if ok:
        with open(state_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, indent=1)
        with open(readme_path, encoding="utf-8") as f:
            readme = f.read()
        a, b = readme.index(START) + len(START), readme.index(END)
        readme = readme[:a] + "\n" + render(state, repo) + "\n" + readme[b:]
        with open(readme_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(readme)

    with open(result_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"@{user} {msg}\n\nBack to the board: https://github.com/{repo}\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
