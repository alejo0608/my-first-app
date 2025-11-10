from collections import deque
from typing import List, Tuple


class FlowNetwork:
    def __init__(self, n: int):
        """
        n: número de nodos de la red (0 .. n-1)
        capacity[u][v]: capacidad máxima permitida en la arista dirigida u -> v
        """
        self.n = n
        self.capacity = [[0] * n for _ in range(n)]

    def add_edge(self, u: int, v: int, c: int) -> None:
        """
        Agrega (o acumula) capacidad dirigida u -> v.
        Si ya había capacidad, se suma.
        """
        self.capacity[u][v] += c

    # -------------------------------------------------
    # FORD-FULKERSON BÁSICO (camino aumentante por DFS)
    # -------------------------------------------------

    def _dfs_find_path(self, s: int, t: int, residual: List[List[int]], parent: List[int]) -> bool:
        """
        Busca un camino aumentante s -> t en la red residual usando DFS.
        Si lo encuentra, llena 'parent[v]' con el nodo anterior en el camino.
        Retorna True si llegó a t, False si no.
        """
        n = self.n
        visited = [False] * n
        stack = [s]
        visited[s] = True
        parent[s] = -1  # la raíz no tiene padre

        while stack:
            u = stack.pop()  # DFS: LIFO
            if u == t:
                return True

            # Explorar todos los posibles v
            for v in range(n):
                # Hay capacidad residual disponible y no he visitado v
                if not visited[v] and residual[u][v] > 0:
                    visited[v] = True
                    parent[v] = u
                    stack.append(v)

        return visited[t]

    def basicFordFulkerson(self, s: int, t: int) -> Tuple[int, List[List[int]]]:
        """
        Implementación básica de Ford-Fulkerson:
        - Usa DFS para encontrar caminos aumentantes.
        - Retorna:
            max_flow: valor numérico del flujo máximo
            flow[u][v]: flujo final que va por cada arista u -> v
        """
        n = self.n

        # Copiamos la matriz de capacidades para construir la red residual
        residual = [row[:] for row in self.capacity]

        # Para reconstruir el camino aumentante
        parent = [-1] * n

        max_flow = 0

        # Mientras exista un camino aumentante
        while self._dfs_find_path(s, t, residual, parent):
            # 1. Encontrar el cuello de botella (bottleneck)
            bottleneck = float('inf')
            v = t
            while v != s:
                u = parent[v]
                bottleneck = min(bottleneck, residual[u][v])
                v = u

            # 2. Aumentar el flujo a lo largo del camino y actualizar residual
            v = t
            while v != s:
                u = parent[v]
                residual[u][v] -= bottleneck
                residual[v][u] += bottleneck   # arista inversa
                v = u

            # 3. Agregar al flujo total
            max_flow += bottleneck

        # Calcular la matriz de flujo final a partir de (capacidad original - residual)
        flow = [[0] * n for _ in range(n)]
        for u in range(n):
            for v in range(n):
                if self.capacity[u][v] > 0:
                    # lo que salió realmente por u->v fue capacidad_original - capacidad_residual_actual
                    flow[u][v] = self.capacity[u][v] - residual[u][v]

        return max_flow, flow

    # ----------------------------------------
    # EDMONDS-KARP (camino aumentante por BFS)
    # ----------------------------------------

    def _bfs_find_path(self, s: int, t: int, residual: List[List[int]], parent: List[int]) -> bool:
        """
        Busca un camino aumentante s -> t en la red residual usando BFS.
        Llenamos parent[v] igual que antes.
        Retorna True si se llegó a t, sino False.
        """
        n = self.n
        visited = [False] * n
        q = deque()

        q.append(s)
        visited[s] = True
        parent[s] = -1

        while q:
            u = q.popleft()  # BFS: FIFO
            if u == t:
                break

            for v in range(n):
                if not visited[v] and residual[u][v] > 0:
                    visited[v] = True
                    parent[v] = u
                    q.append(v)

        return visited[t]

    def edmondsKarp(self, s: int, t: int) -> Tuple[int, List[List[int]]]:
        """
        Implementación de Edmonds-Karp:
        - Igual idea que Ford-Fulkerson
        - PERO el camino aumentante se busca con BFS
        - Retorna:
            max_flow: valor del flujo máximo
            flow[u][v]: flujo final por cada arista u -> v
        """
        n = self.n

        residual = [row[:] for row in self.capacity]
        parent = [-1] * n

        max_flow = 0

        # Mientras exista un camino aumentante más corto (BFS)
        while self._bfs_find_path(s, t, residual, parent):
            # 1. cuello de botella
            bottleneck = float('inf')
            v = t
            while v != s:
                u = parent[v]
                bottleneck = min(bottleneck, residual[u][v])
                v = u

            # 2. Actualizar red residual
            v = t
            while v != s:
                u = parent[v]
                residual[u][v] -= bottleneck
                residual[v][u] += bottleneck
                v = u

            # 3. Sumar al flujo total
            max_flow += bottleneck

        # reconstruir flujo final
        flow = [[0] * n for _ in range(n)]
        for u in range(n):
            for v in range(n):
                if self.capacity[u][v] > 0:
                    flow[u][v] = self.capacity[u][v] - residual[u][v]

        return max_flow, flow


# -------------------------------------------------
# Ejemplo mínimo de uso 
# -------------------------------------------------
if __name__ == "__main__":
    # Red de ejemplo con 4 nodos: 0 = s, 3 = t
    net = FlowNetwork(4)
    net.add_edge(0, 1, 10)
    net.add_edge(0, 2, 5)
    net.add_edge(1, 2, 15)
    net.add_edge(1, 3, 10)
    net.add_edge(2, 3, 10)

    mf_ff, flow_ff = net.basicFordFulkerson(0, 3)
    mf_ek, flow_ek = net.edmondsKarp(0, 3)

    print("Ford-Fulkerson -> max flow:", mf_ff)
    print("Edmonds-Karp   -> max flow:", mf_ek)
    print("Flujo por arista (FF):")
    for row in flow_ff:
        print(row)
    print("Flujo por arista (EK):")
    for row in flow_ek:
        print(row)
