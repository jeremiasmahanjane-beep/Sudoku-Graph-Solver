import random
import time
from typing import List, Set, Tuple

import streamlit as st

N = 9
DIGITS = set(range(1, 10))
Cell = Tuple[int, int]

def build_graph():
    """Cada uma das 81 células é um vértice; arestas ligam células em conflito."""
    neighbors = {}
    for r in range(N):
        for c in range(N):
            linked = set()
            linked.update((r, j) for j in range(N) if j != c)
            linked.update((i, c) for i in range(N) if i != r)
            br, bc = (r // 3) * 3, (c // 3) * 3
            linked.update(
                (i, j)
                for i in range(br, br + 3)
                for j in range(bc, bc + 3)
                if (i, j) != (r, c)
            )
            neighbors[(r, c)] = linked
    return neighbors

GRAPH = build_graph()

def valid_value(board, cell, value):
    r, c = cell
    return all(board[i][j] != value for i, j in GRAPH[cell])

def candidates(board, cell):
    used = {board[i][j] for i, j in GRAPH[cell] if board[i][j] != 0}
    return DIGITS - used

def find_best_empty(board):
    """Heurística MRV: escolhe a célula vazia com menos candidatos."""
    best, best_options = None, None
    for r in range(N):
        for c in range(N):
            if board[r][c] == 0:
                opts = candidates(board, (r, c))
                if best is None or len(opts) < len(best_options):
                    best, best_options = (r, c), opts
                    if len(opts) <= 1:
                        return best, best_options
    return best, best_options

def solve(board, stats=None):
    """Resolve por backtracking e contabiliza tentativas, chamadas e retrocessos.

    Uma tentativa corresponde a testar/atribuir um valor candidato a uma célula.
    """
    if stats is None:
        stats = {"attempts": 0, "recursive_calls": 0, "backtracks": 0}

    stats["recursive_calls"] += 1
    cell, options = find_best_empty(board)
    if cell is None:
        return True
    if not options:
        return False

    r, c = cell
    for value in sorted(options):
        stats["attempts"] += 1
        board[r][c] = value
        if solve(board, stats):
            return True
        board[r][c] = 0
        stats["backtracks"] += 1
    return False

def count_solutions(board, limit=2):
    """Conta soluções até 'limit'; usado para identificar solução única."""
    cell, options = find_best_empty(board)
    if cell is None:
        return 1
    if not options:
        return 0
    r, c = cell
    total = 0
    for value in options:
        board[r][c] = value
        total += count_solutions(board, limit - total)
        board[r][c] = 0
        if total >= limit:
            return total
    return total

def generate_solution():
    board = [[0] * 9 for _ in range(9)]
    # Preenchimento aleatório com o mesmo resolvedor por backtracking.
    def fill():
        cell, options = find_best_empty(board)
        if cell is None:
            return True
        r, c = cell
        values = list(options)
        random.shuffle(values)
        for value in values:
            board[r][c] = value
            if fill():
                return True
            board[r][c] = 0
        return False
    fill()
    return board

def generate_puzzle(clues):
    solution = generate_solution()
    puzzle = [row[:] for row in solution]
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    # Mantém exatamente a quantidade pedida de pistas. Como partimos de
    # uma solução completa, o tabuleiro sempre possui pelo menos uma solução.
    for r, c in cells[:81 - clues]:
        puzzle[r][c] = 0
    return puzzle, solution

def validate_board(board):
    for r in range(9):
        vals = [v for v in board[r] if v]
        if len(vals) != len(set(vals)):
            return False, f"Há números repetidos na linha {r + 1}."
    for c in range(9):
        vals = [board[r][c] for r in range(9) if board[r][c]]
        if len(vals) != len(set(vals)):
            return False, f"Há números repetidos na coluna {c + 1}."
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            vals = [board[r][c] for r in range(br, br+3)
                    for c in range(bc, bc+3) if board[r][c]]
            if len(vals) != len(set(vals)):
                return False, "Há números repetidos em um bloco 3×3."
    return True, "Tabuleiro sem conflitos."

def board_html(board, givens=None, solved=False):
    rows = []
    for r in range(9):
        cells = []
        for c in range(9):
            value = board[r][c]
            cls = "given" if givens and givens[r][c] else ("filled" if value else "empty")
            if solved and value and givens and not givens[r][c]:
                cls = "solution"
            right = " thick-right" if c in (2, 5) else ""
            bottom = " thick-bottom" if r in (2, 5) else ""
            cells.append(f'<td class="{cls}{right}{bottom}">{value if value else ""}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return '<table class="sudoku">' + "".join(rows) + "</table>"

st.set_page_config(page_title="Sudoku Graph Solver", page_icon="🧩", layout="centered")
st.markdown("""
<style>
.block-container {max-width: 900px; padding-top: 2rem;}
.hero {padding:1.2rem 1.4rem;border-radius:18px;background:linear-gradient(120deg,#14213d,#253b66);color:white;margin-bottom:1rem}
.hero h1 {margin:0;color:white;font-size:2rem}
.hero p {margin:.35rem 0 0;color:#dbeafe}
.sudoku {border-collapse:collapse;margin:1rem auto;table-layout:fixed;width:min(100%,540px);aspect-ratio:1}
.sudoku td {border:1px solid #8b96a8;width:11.11%;height:11.11%;text-align:center;font-size:clamp(15px,3.2vw,25px);font-weight:650;color:#172033}
.sudoku .given {background:#dbeafe;color:#163b70}
.sudoku .solution {background:#dcfce7;color:#166534}
.sudoku .empty {background:#fff}
.sudoku .thick-right {border-right:3px solid #26354d}
.sudoku .thick-bottom {border-bottom:3px solid #26354d}
.legend {display:flex;gap:1rem;justify-content:center;flex-wrap:wrap;font-size:.9rem}
.dot {display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:middle}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🧩 Sudoku Graph Solver</h1><p>Teoria dos Grafos · Coloração · Backtracking</p></div>', unsafe_allow_html=True)
st.write("Cada célula é um vértice. Células que partilham linha, coluna ou bloco 3×3 são vizinhas no grafo e não podem receber a mesma cor (número).")

if "puzzle" not in st.session_state:
    st.session_state.puzzle = None
    st.session_state.solution = None
    st.session_state.result = None
    st.session_state.elapsed = None

clues = st.slider("Quantidade de pistas iniciais", min_value=17, max_value=81, value=35)
col1, col2 = st.columns(2)
with col1:
    if st.button("🎲 Gerar Sudoku", use_container_width=True, type="primary"):
        p, s = generate_puzzle(clues)
        st.session_state.puzzle = p
        st.session_state.solution = s
        st.session_state.result = None
        st.session_state.elapsed = None
with col2:
    solve_clicked = st.button("✨ Resolver Sudoku", use_container_width=True)

if st.session_state.puzzle is not None:
    puzzle = st.session_state.puzzle
    givens = [[v != 0 for v in row] for row in puzzle]
    st.markdown("### Tabuleiro gerado")
    st.markdown(board_html(puzzle, givens), unsafe_allow_html=True)
    st.markdown('<div class="legend"><span><i class="dot" style="background:#dbeafe"></i>Pistas iniciais</span><span><i class="dot" style="background:#fff;border:1px solid #8b96a8"></i>Vazias</span><span><i class="dot" style="background:#dcfce7"></i>Números encontrados</span></div>', unsafe_allow_html=True)
    actual = sum(v != 0 for row in puzzle for v in row)
    st.caption(f"{actual} pistas · 81 vértices · 20 vizinhos distintos por vértice.")

    if solve_clicked:
        working = [row[:] for row in puzzle]
        stats = {"attempts": 0, "recursive_calls": 0, "backtracks": 0}
        start = time.perf_counter()
        ok = solve(working, stats)
        elapsed = time.perf_counter() - start
        st.session_state.result = working if ok else None
        st.session_state.elapsed = elapsed
        st.session_state.solve_stats = stats
        if ok:
            st.success("Coloração válida encontrada: o Sudoku foi resolvido.")
        else:
            st.error("Não foi encontrada uma solução para este tabuleiro.")

    if st.session_state.result is not None:
        st.markdown("### Solução")
        st.markdown(board_html(st.session_state.result, givens, solved=True), unsafe_allow_html=True)
        st.metric("Tempo de resolução", f"{st.session_state.elapsed:.6f} s")
        stats = st.session_state.solve_stats or {
            "attempts": 0, "recursive_calls": 0, "backtracks": 0
        }
        m1, m2, m3 = st.columns(3)
        m1.metric("Tentativas", f"{stats['attempts']:,}".replace(",", "."))
        m2.metric("Chamadas recursivas", f"{stats['recursive_calls']:,}".replace(",", "."))
        m3.metric("Retrocessos", f"{stats['backtracks']:,}".replace(",", "."))
        st.caption(
            "Uma tentativa é cada valor candidato que o algoritmo experimenta numa célula. "
            "Retrocessos contam as tentativas desfeitas quando não levam a uma solução."
        )
        st.caption("Azul: pistas preservadas · Verde: valores atribuídos pelo algoritmo.")

    with st.expander("Validar um tabuleiro manualmente"):
        st.write("Introduza os números na matriz abaixo. Use 0 para células vazias.")
        manual = []
        for r in range(9):
            cols = st.columns(9, gap="small")
            row = []
            for c in range(9):
                row.append(cols[c].number_input(
                    f"L{r+1} C{c+1}", min_value=0, max_value=9, value=0,
                    step=1, key=f"manual_{r}_{c}", label_visibility="collapsed"
                ))
            manual.append(row)
        if st.button("Verificar conflitos"):
            ok, message = validate_board(manual)
            if ok:
                st.success(message)
            else:
                st.error(message)
else:
    st.info("Escolha a quantidade de pistas e clique em **Gerar Sudoku** para começar.")

with st.expander("Como a modelagem em grafo funciona"):
    st.markdown("""
    - **Vértices:** as 81 células, identificadas por (linha, coluna).
    - **Arestas:** ligam duas células que estão na mesma linha, coluna ou região 3×3.
    - **Cores:** os números de 1 a 9.
    - **Pistas:** vértices já coloridos, que o algoritmo não altera.
    - **Algoritmo:** backtracking com heurística MRV (escolhe primeiro a célula com menos candidatos).
    """)
st.caption("Nota: a geração garante a quantidade exata de pistas e pelo menos uma solução. Não garante unicidade para todas as quantidades de pistas.")
