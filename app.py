from __future__ import annotations

import time

import streamlit as st

from alpha_beta import best_move as alpha_beta_move
from experiments import run_matchup, summarize
from game import GameState
from mcts import best_move as mcts_move

st.set_page_config(page_title="3-Pieces Tic-Tac-Toe AI", page_icon="⭕", layout="wide")


def init_state():
    if "game" not in st.session_state:
        st.session_state.game = GameState()
    if "last_time" not in st.session_state:
        st.session_state.last_time = 0.0
    if "last_ai_info" not in st.session_state:
        st.session_state.last_ai_info = "No AI move yet."


def reset_game():
    st.session_state.game = GameState()
    st.session_state.last_time = 0.0
    st.session_state.last_ai_info = "No AI move yet."


def render_board(disabled: bool = False):
    state: GameState = st.session_state.game
    for r in range(3):
        cols = st.columns(3)
        for c in range(3):
            label = state.board[r][c] if state.board[r][c] else " "
            if cols[c].button(label, key=f"cell-{r}-{c}", use_container_width=True, disabled=disabled or bool(label.strip()) or bool(state.winner)):
                state.apply_move((r, c))
                st.rerun()


def ai_turn(ai_type: str, depth: int, iterations: int):
    state: GameState = st.session_state.game
    if state.winner:
        return

    if ai_type == "AlphaBeta":
        move, score, elapsed = alpha_beta_move(state, depth=depth, ai_player=state.current_player)
        info = f"AlphaBeta chose {move} | score={score} | time={elapsed:.4f}s"
    else:
        move, score, elapsed = mcts_move(state, iterations=iterations, ai_player=state.current_player)
        info = f"MCTS chose {move} | win_rate={score:.3f} | time={elapsed:.4f}s"

    st.session_state.last_time = elapsed
    st.session_state.last_ai_info = info
    if move:
        state.apply_move(move)


def main_page():
    st.title("3-Pieces Tic-Tac-Toe AI")
    st.caption("Each player has only 3 pieces. When a 4th piece is placed, the oldest piece is removed automatically.")

    with st.sidebar:
        st.header("Settings")
        mode = st.selectbox("Game Mode", ["Human vs AI", "AI vs AI"])
        human_player = st.selectbox("Human Player", ["X", "O"], disabled=mode == "AI vs AI")
        ai_x = st.selectbox("X Agent", ["AlphaBeta", "MCTS"])
        ai_o = st.selectbox("O Agent", ["AlphaBeta", "MCTS"])
        depth = st.selectbox("AlphaBeta Depth", [2, 5, 10], index=1)
        iterations = st.slider("MCTS Iterations", 100, 3000, 800, step=100)
        if st.button("Reset Game", use_container_width=True):
            reset_game()
            st.rerun()

    state: GameState = st.session_state.game
    current_agent = ai_x if state.current_player == "X" else ai_o
    human_turn = mode == "Human vs AI" and state.current_player == human_player and not state.winner

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Board")
        render_board(disabled=not human_turn and mode == "Human vs AI")

        if mode == "Human vs AI" and not human_turn and not state.winner:
            if st.button("Run AI Move", use_container_width=True):
                ai_turn(current_agent, depth, iterations)
                st.rerun()

        if mode == "AI vs AI" and not state.winner:
            col1, col2 = st.columns(2)
            if col1.button("Run One AI Move", use_container_width=True):
                ai_turn(current_agent, depth, iterations)
                st.rerun()
            if col2.button("Auto Play Game", use_container_width=True):
                for _ in range(40):
                    if st.session_state.game.winner:
                        break
                    current_agent = ai_x if st.session_state.game.current_player == "X" else ai_o
                    ai_turn(current_agent, depth, iterations)
                st.rerun()

    with right:
        st.subheader("Status")
        st.write(f"Current player: **{state.current_player}**")
        st.write(f"Winner: **{state.winner or 'None'}**")
        st.write(f"Last computation time: **{st.session_state.last_time:.4f}s**")
        st.info(st.session_state.last_ai_info)

        st.subheader("Move History")
        if state.move_history:
            for i, move in enumerate(state.move_history, 1):
                st.write(f"{i}. {move}")
        else:
            st.write("No moves yet.")


def experiments_page():
    st.title("Experiments")
    st.caption("Run AI matchups and compare results.")

    matchup = st.selectbox("Experiment", ["AlphaBeta vs AlphaBeta", "AlphaBeta vs MCTS", "MCTS vs MCTS"])
    games = st.slider("Number of games", 1, 100, 10)
    depth = st.selectbox("AlphaBeta Depth", [2, 5, 10], index=1, key="exp_depth")
    iterations = st.slider("MCTS Iterations", 100, 3000, 800, step=100, key="exp_iter")

    if st.button("Run Experiment", use_container_width=True):
        if matchup == "AlphaBeta vs AlphaBeta":
            x, o = "AlphaBeta", "AlphaBeta"
        elif matchup == "AlphaBeta vs MCTS":
            x, o = "AlphaBeta", "MCTS"
        else:
            x, o = "MCTS", "MCTS"

        with st.spinner("Running experiment..."):
            df = run_matchup(x, o, games=games, depth=depth, iterations=iterations)
            summary = summarize(df)

        st.success(f"Done in {df.attrs.get('total_time', 0)}s")
        st.subheader("Summary")
        st.dataframe(summary, use_container_width=True)
        st.subheader("Full Results")
        st.dataframe(df, use_container_width=True)


def about_page():
    st.title("About")
    st.write(
        "This project implements a Python Streamlit version of 3-Pieces Tic-Tac-Toe with Alpha-Beta Pruning and MCTS."
    )
    st.markdown(
        """
        **Rules**
        - 3x3 board
        - X and O players
        - Maximum 3 pieces per player
        - Placing a 4th piece removes that player's oldest piece
        - Wins are detected by rows, columns, and diagonals
        """
    )


init_state()
page = st.sidebar.radio("Page", ["Game", "Experiments", "About"])
if page == "Game":
    main_page()
elif page == "Experiments":
    experiments_page()
else:
    about_page()
