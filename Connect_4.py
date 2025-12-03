# connect4.py
import streamlit as st
import random

st.set_page_config(page_title="Connect Four", page_icon="🟣")
st.title("🔴 Connect Four — Streamlit (Single File)")

ROWS = 6
COLS = 7
EMPTY = 0
P1 = 1  # 🔴
P2 = 2  # 🟡

EMOJI = {EMPTY: "⚪", P1: "🔴", P2: "🟡"}

# --- Session state init ---
if "board" not in st.session_state:
    st.session_state.board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
if "current_player" not in st.session_state:
    st.session_state.current_player = P1
if "winner" not in st.session_state:
    st.session_state.winner = None
if "game_over" not in st.session_state:
    st.session_state.game_over = False
if "last_move" not in st.session_state:
    st.session_state.last_move = None  # (r,c)
if "mode" not in st.session_state:
    st.session_state.mode = "2 Players"

# --- Helpers ---
def reset_game():
    st.session_state.board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
    st.session_state.current_player = P1
    st.session_state.winner = None
    st.session_state.game_over = False
    st.session_state.last_move = None

def drop_disc(col, player):
    """Drop a disc into column `col` for `player`. Return (row, col) or None if column full."""
    for r in range(ROWS-1, -1, -1):
        if st.session_state.board[r][col] == EMPTY:
            st.session_state.board[r][col] = player
            st.session_state.last_move = (r, col)
            return (r, col)
    return None

def check_win(board, player, last):
    """Check if `player` has 4 in a row. If `last` is provided, we can optimize using last move."""
    if last is None:
        # Full scan (fallback)
        rng = [(dr,dc) for dr in (-1,0,1) for dc in (-1,0,1) if not (dr==0 and dc==0)]
        for r in range(ROWS):
            for c in range(COLS):
                if board[r][c] != player:
                    continue
                for dr,dc in rng:
                    cnt = 1
                    rr,cc = r+dr, c+dc
                    while 0<=rr<ROWS and 0<=cc<COLS and board[rr][cc]==player:
                        cnt += 1
                        if cnt>=4:
                            return True
                        rr += dr; cc += dc
        return False

    r0, c0 = last
    # directions (dr,dc) — check both ways and sum
    directions = [(0,1), (1,0), (1,1), (1,-1)]
    for dr, dc in directions:
        count = 1
        # forward
        rr, cc = r0+dr, c0+dc
        while 0<=rr<ROWS and 0<=cc<COLS and board[rr][cc]==player:
            count += 1
            rr += dr; cc += dc
        # backward
        rr, cc = r0-dr, c0-dc
        while 0<=rr<ROWS and 0<=cc<COLS and board[rr][cc]==player:
            count += 1
            rr -= dr; cc -= dc
        if count >= 4:
            return True
    return False

def is_board_full(board):
    return all(board[0][c] != EMPTY for c in range(COLS))

def available_columns(board):
    return [c for c in range(COLS) if board[0][c] == EMPTY]

def ai_random_move():
    cols = available_columns(st.session_state.board)
    if not cols:
        return None
    return random.choice(cols)

# --- Sidebar controls ---
with st.sidebar:
    st.header("Mode & Controls")
    mode = st.selectbox("Play mode", ["2 Players", "Vs Random CPU"], index=0)
    st.session_state.mode = mode
    if st.button("Reset Game"):
        reset_game()

# --- Game actions: drop buttons ---
st.subheader(f"Turn: {'🔴 Player 1' if st.session_state.current_player==P1 else '🟡 Player 2'}")

if st.session_state.game_over:
    if st.session_state.winner is None:
        st.info("Game ended in a draw.")
    else:
        winner_label = "🔴 Player 1" if st.session_state.winner==P1 else "🟡 Player 2"
        st.success(f"🎉 {winner_label} wins!")
    st.markdown("---")

cols_buttons = st.columns(COLS)
for i, col in enumerate(cols_buttons):
    # disable button if column full or game over
    disabled = st.session_state.board[0][i] != EMPTY or st.session_state.game_over
    if col.button(f"▼ {i+1}", key=f"drop_{i}", disabled=disabled):
        if not st.session_state.game_over:
            placed = drop_disc(i, st.session_state.current_player)
            if placed is not None:
                # check win
                if check_win(st.session_state.board, st.session_state.current_player, placed):
                    st.session_state.winner = st.session_state.current_player
                    st.session_state.game_over = True
                elif is_board_full(st.session_state.board):
                    st.session_state.winner = None
                    st.session_state.game_over = True
                else:
                    # next player's turn
                    st.session_state.current_player = P1 if st.session_state.current_player==P2 else P2
            else:
                st.warning("This column is full. Choose another one.")
        st.experimental_rerun()

# --- Render board ---
def render_board(board):
    # We'll render rows from top to bottom
    lines = []
    for r in range(ROWS):
        row_emojis = [EMOJI[board[r][c]] for c in range(COLS)]
        # join with spaces for nice look
        lines.append(" ".join(row_emojis))
    board_md = "\n".join(lines)
    st.markdown(f"<pre style='font-size:22px; line-height:1.1'>{board_md}</pre>", unsafe_allow_html=True)

render_board(st.session_state.board)

# --- Auto CPU move (if selected) ---
# If mode is CPU and it's P2's turn and game not over -> make CPU move automatically
if st.session_state.mode == "Vs Random CPU" and not st.session_state.game_over and st.session_state.current_player == P2:
    # make a move
    chosen = ai_random_move()
    if chosen is not None:
        drop_disc(chosen, P2)
        # check win
        if check_win(st.session_state.board, P2, st.session_state.last_move):
            st.session_state.winner = P2
            st.session_state.game_over = True
        elif is_board_full(st.session_state.board):
            st.session_state.winner = None
            st.session_state.game_over = True
        else:
            st.session_state.current_player = P1
    st.experimental_rerun()

# --- Footer info ---
st.markdown("---")
if st.session_state.last_move:
    lr, lc = st.session_state.last_move
    st.write(f"Last move: row {lr+1}, col {lc+1}")
else:
    st.write("No moves yet.")

st.write("Tips: Click a column's ▼ button to drop a disc. Play mode 'Vs Random CPU' makes the CPU play random valid columns.")
