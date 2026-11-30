# entities/agents/minimax_agent.py
from entities.entity import Entity


class MinimaxAgent(Entity):

    # Inicializa la posición del agente y el límite de movimientos simulados hacia el futuro
    def __init__(self, x, y, max_depth=4):
        super().__init__(x, y)
        self.max_depth = max_depth

    # Calcula la distancia Manhattan entre dos coordenadas (x, y)
    def heuristic(self, pos1, pos2):
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    # Verifica si la simulación llegó a un estado terminal (captura o escape)
    def test_terminal(self, estado):
        return (
            estado["agente"] == estado["jugador"]
            or estado["jugador"] == estado["salida"]
        )

    # Evalúa el puntaje del tablero desde la perspectiva de MAX (utilidad terminal o heurística)
    def eval_estado(self, estado, profundidad):
        agente = estado["agente"]
        jugador = estado["jugador"]
        salida = estado["salida"]

        # Captura: Premia atrapar al jugador lo antes posible y mayor profundidad restante
        if agente == jugador:
            return 100 + profundidad
        # Escape: Penaliza más fuerte si el jugador llega rápido a la salida
        if jugador == salida:
            return -100 - profundidad

        dist_agente_jugador = self.heuristic(agente, jugador)
        dist_jugador_salida = self.heuristic(jugador, salida)

        # Priorizar acercarse al jugador (peso de -2) mientras se intenta mantenerlo lejos de la salida (+1)
        return (-2 * dist_agente_jugador) + dist_jugador_salida

    # Genera los pares (acción, nuevo_estado) válidos para el jugador en turno y alterna el turno
    def sucesores(self, estado, grid_parser):
        if self.test_terminal(estado):
            return []

        turno = estado["turno"]
        lista = []

        if turno == "MAX":
            ax, ay = estado["agente"]
            for nueva_pos in self.get_valid_neighbors(ax, ay, grid_parser):
                nuevo_estado = {
                    "agente": nueva_pos,
                    "jugador": estado["jugador"],
                    "salida": estado["salida"],
                    "turno": "MIN",
                }
                lista.append((nueva_pos, nuevo_estado))
        else:
            jx, jy = estado["jugador"]
            for nueva_pos in self.get_valid_neighbors(jx, jy, grid_parser):
                nuevo_estado = {
                    "agente": estado["agente"],
                    "jugador": nueva_pos,
                    "salida": estado["salida"],
                    "turno": "MAX",
                }
                lista.append((nueva_pos, nuevo_estado))

        return lista

    # Turno de MAX: busca el puntaje más alto y aplica poda beta si v >= beta
    def max_valor_ab(self, estado, alfa, beta, profundidad, grid_parser):
        if self.test_terminal(estado) or profundidad == 0:
            return self.eval_estado(estado, profundidad)

        v = -float("inf")

        for _ , s in self.sucesores(estado, grid_parser):
            v = max(v, self.min_valor_ab(s, alfa, beta, profundidad - 1, grid_parser))

            if v >= beta:
                return v

            alfa = max(alfa, v)

        return v

    # Turno de MIN: simula la mejor respuesta del jugador y aplica poda alfa si v <= alfa
    def min_valor_ab(self, estado, alfa, beta, profundidad, grid_parser):
        if self.test_terminal(estado) or profundidad == 0:
            return self.eval_estado(estado, profundidad)

        v = float("inf")

        for _ , s in self.sucesores(estado, grid_parser):
            v = min(v, self.max_valor_ab(s, alfa, beta, profundidad - 1, grid_parser))

            if v <= alfa:
                return v

            beta = min(beta, v)

        return v

    # Evalúa las jugadas iniciales desde la raíz y retorna la coordenada óptima para MAX
    def decision_alfa_beta(self, estado, grid_parser):

        mejor_valor = -float("inf")
        mejor_accion = estado["agente"]

        alfa = -float("inf")
        beta = float("inf")

        for accion, s in self.sucesores(estado, grid_parser):
            v = self.min_valor_ab(s, alfa, beta, self.max_depth - 1, grid_parser)

            if v > mejor_valor:
                mejor_valor = v
                mejor_accion = accion

            alfa = max(alfa, mejor_valor)

        return mejor_accion

    # Arma el estado actual del tablero, calcula la decisión óptima y mueve al agente una casilla
    def take_turn(self, player_pos, grid_parser, exit_pos=None):
  
        if exit_pos is None:
            # Toma la salida desde grid_parser si existe; si no, usa la esquina superior derecha (9, 0)
            exit_pos = getattr(grid_parser, "exit_pos", (9, 0))

        estado_actual = {
            "agente": (self.x, self.y),
            "jugador": player_pos,
            "salida": exit_pos,
            "turno": "MAX",
        }

        siguiente_paso = self.decision_alfa_beta(estado_actual, grid_parser)
        self.x, self.y = siguiente_paso[0], siguiente_paso[1]
