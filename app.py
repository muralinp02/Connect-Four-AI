import math
import streamlit as st
from game_logic import (
    ROWS,
    COLS,
    EMPTY,
    PLAYER,
    AI,
    create_board,
    drop_piece,
    is_valid_location,
    get_next_open_row,
    winning_move,
    get_valid_locations,
    minimax,
)

st.set_page_config(
    page_title="Connect Four AI",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
st.markdown("""
<style>
.main-title {
    text-align: center;
    font-size: 2.2rem;
    font-weight: 700;
    margin-bottom: 0.25rem;
}
.sub-text {
    text-align: center;
    color: #666;
    margin-bottom: 1rem;
}
.status-box {
    padding: 0.8rem 1rem;
    border-radius: 12px;
    margin: 0.8rem 0 1rem 0;
    font-weight: 600;
    text-align: center;
    background: #f3f4f6;
    border: 1px solid #e5e7eb;
}
.board-wrap {
    display: flex;
    justify-content: center;
    margin-top: 1rem;
    margin-bottom: 1rem;
}
.board-row {
    display: flex;
    justify-content: center;
}
.cell {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    margin: 4px;
    display: inline-block;
    border: 2px solid #1f2937;
}
.board-bg {
    background-color: #2563eb;
    padding: 12px;
    border-radius: 18px;
    display: inline-block;
    box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}
.legend {
    text-align: center;
    margin-top: 0.5rem;
    color: #444;
}
.small-note {
    text-align: center;
    color: #777;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)


# ---------- Helpers ----------
def get_ai_depth(level: str) -> int:
    if level == "Easy":
        return 2
    if level == "Medium":
        return 4
    return 5


def reset_game():
    st.session_state.board = create_board()
    st.session_state.game_over = False
    st.session_state.turn = PLAYER
    st.session_state.message = "Your turn."
    st.session_state.winner = None
    st.session_state.moves = 0


def render_board(board):
    color_map = {
        EMPTY: "#ffffff",
        PLAYER: "#ef4444",   # red
        AI: "#facc15",       # yellow
    }

    html = '<div class="board-wrap"><div class="board-bg">'
    for row in board:
        html += '<div class="board-row">'
        for cell in row:
            html += f'<div class="cell" style="background-color:{color_map[cell]};"></div>'
        html += '</div>'
    html += '</div></div>'
    st.markdown(html, unsafe_allow_html=True)


def make_player_move(col: int):
    if st.session_state.game_over or st.session_state.turn != PLAYER:
        return

    board = st.session_state.board

    if not is_valid_location(board, col):
        st.session_state.message = f"Column {col} is full. Choose another one."
        return

    row = get_next_open_row(board, col)
    drop_piece(board, row, col, PLAYER)
    st.session_state.moves += 1

    if winning_move(board, PLAYER):
        st.session_state.game_over = True
        st.session_state.winner = PLAYER
        st.session_state.message = "You win! 🔴"
    elif len(get_valid_locations(board)) == 0:
        st.session_state.game_over = True
        st.session_state.message = "It's a draw!"
    else:
        st.session_state.turn = AI
        st.session_state.message = "AI is thinking..."


# ---------- Session State ----------
if "board" not in st.session_state:
    st.session_state.board = create_board()

if "game_over" not in st.session_state:
    st.session_state.game_over = False

if "turn" not in st.session_state:
    st.session_state.turn = PLAYER

if "message" not in st.session_state:
    st.session_state.message = "Your turn."

if "winner" not in st.session_state:
    st.session_state.winner = None

if "moves" not in st.session_state:
    st.session_state.moves = 0


# ---------- Sidebar ----------
with st.sidebar:
    st.header("Game Settings")
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
    st.write(f"AI search depth: **{get_ai_depth(difficulty)}**")
    st.write(f"Moves played: **{st.session_state.moves}**")
    if st.button("Restart Game", use_container_width=True):
        reset_game()
        st.rerun()

    st.markdown("---")
    st.write("**You:** 🔴 Red")
    st.write("**AI:** 🟡 Yellow")


# ---------- Main UI ----------
st.markdown('<div class="main-title">Connect Four AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-text">Play against Minimax + Alpha-Beta Pruning</div>',
    unsafe_allow_html=True
)

st.markdown(f'<div class="status-box">{st.session_state.message}</div>', unsafe_allow_html=True)

st.subheader("Choose a column")
button_cols = st.columns(COLS)

for col in range(COLS):
    with button_cols[col]:
        st.button(
            f"{col}",
            key=f"col_{col}",
            on_click=make_player_move,
            args=(col,),
            use_container_width=True,
            disabled=st.session_state.game_over or st.session_state.turn != PLAYER
        )

render_board(st.session_state.board)

st.markdown(
    '<div class="legend">⚪ Empty &nbsp;&nbsp; 🔴 Player &nbsp;&nbsp; 🟡 AI</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="small-note">Board size: 6 rows × 7 columns</div>',
    unsafe_allow_html=True
)

# ---------- AI Turn ----------
if not st.session_state.game_over and st.session_state.turn == AI:
    board = st.session_state.board
    depth = get_ai_depth(difficulty)
    col, _ = minimax(board, depth, -math.inf, math.inf, True)

    if col is not None and is_valid_location(board, col):
        row = get_next_open_row(board, col)
        drop_piece(board, row, col, AI)
        st.session_state.moves += 1

        if winning_move(board, AI):
            st.session_state.game_over = True
            st.session_state.winner = AI
            st.session_state.message = "AI wins! 🟡"
        elif len(get_valid_locations(board)) == 0:
            st.session_state.game_over = True
            st.session_state.message = "It's a draw!"
        else:
            st.session_state.turn = PLAYER
            st.session_state.message = "Your turn."

    st.rerun()