# Sudoku Graph Solver

Aplicação acadêmica em Python + Streamlit para a Atividade 4: Sudoku.

## Requisitos
- Python 3.10 ou superior

## Instalação
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
pip install -r requirements.txt
```

## Executar
```bash
streamlit run app.py
```
Abra o endereço local mostrado no terminal. O Streamlit adapta a interface para computador e celular.

## Modelagem
- 81 vértices, um por célula.
- Arestas entre células que partilham linha, coluna ou bloco 3×3.
- Números de 1 a 9 como cores.
- Pistas iniciais são valores fixos.
- Resolução por backtracking com heurística MRV.

## Observação importante
O gerador parte de uma solução completa e remove células aleatoriamente, preservando exatamente o número de pistas escolhido e garantindo pelo menos uma solução. A unicidade não é garantida em todos os tabuleiros, sobretudo com poucas pistas.


## Estatísticas do algoritmo

Ao resolver um Sudoku, a interface apresenta:
- **Tentativas:** quantidade de valores candidatos testados pelo backtracking.
- **Chamadas recursivas:** quantidade de chamadas feitas à função de resolução.
- **Retrocessos:** quantidade de atribuições desfeitas porque não conduziram a uma solução.
- **Tempo de resolução:** tempo medido durante a execução do algoritmo.
