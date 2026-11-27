#!/usr/bin/env python
# coding: utf-8

# In[14]:


from collections import deque

# -----------------------------
# File Handling
# -----------------------------
def read_file(filename):
    with open(filename, "r") as file:
        rows, cols = map(int, file.readline().split())
        grid = []
        for _ in range(rows):
            grid.append(file.readline().split())
    return rows, cols, grid


# -----------------------------
# Task 1: State Space Functions
# -----------------------------
def get_state(row, col):
    return (row, col)

def initial_state(grid):
    i=0
    j=0
    row=len(grid)
    col=len(grid[0])
    for i in range(row):
        for j in range(col):
            if grid[i][j] == 'S':
                return (i,j)


def goal_test(state, grid):
        if grid[state[0]][state[1]] == 'G':
            return True
        return False

def actions(state, grid):
    r, c = state
    rows = len(grid)
    cols = len(grid[0])

    possible_moves = [(-1,0), (1,0), (0,-1), (0,1)]
    valid_actions = []

    for pr, pc in possible_moves:
        new_row = r + pr
        new_col = c + pc

        if 0 <= new_row < rows and 0 <= new_col < cols:
            if grid[new_row][new_col] != '#':
                valid_actions.append((pr, pc))

    return valid_actions


def transition(state, action): 
    r,c=state
    new_row,new_col=action

    return (r + new_row, c + new_col)


# -----------------------------
# Search Algorithms
# -----------------------------
def bfs(grid, start, goal, rows, cols):
    path = []
    nodes_explored = 0
    explored = []
    parent= {}
    queue=deque([start])
    explored.append(start)

    while queue:
        node=queue.popleft()
        nodes_explored=nodes_explored+1

        if node == goal:
            break

        for  action in actions(node,grid):
           neighbour=transition(node,action)
           if neighbour not in explored:
                queue.append(neighbour)
                explored.append(neighbour)
                parent[neighbour]=node

    if node != goal:
        return path, nodes_explored

    node=goal
    while node!=start :
        path.append(node)
        node=parent[node]

    path.append(start)      
    path.reverse()  

    return path, nodes_explored


def dfs(grid, start, goal, rows, cols):
    path=[]
    nodes_explored = 0
    explored=[]
    parent={}
    stack=[start]
    explored.append(start)

    while stack :
        node=stack.pop()
        nodes_explored=nodes_explored+1

        if node == goal:
            break

        for action in actions(node,grid):
            neighbour=transition(node,action)

            if neighbour not in explored:
                stack.append(neighbour)
                explored.append(neighbour)
                parent[neighbour]=node

    if node != goal :
        return path, nodes_explored

    node=goal
    while node!=start :
        path.append(node)
        node=parent[node]

    path.append(start) 
    path.reverse()

    return path, nodes_explored


# -----------------------------
# Output Handling
# -----------------------------
def write_output(filename, content):
    with open(filename, "w") as file:
        file.write(content)


# -----------------------------
# Main Program
# -----------------------------
def main():
    rows, cols, grid = read_file("campus.txt")

    start = initial_state(grid)
    i,j=start
    goal=None
    for i in range(rows):
        for j in range(cols):
            if grid[i][j] == 'G':
                goal=(i,j)
                break
        if goal:
            break

    if goal is None:
        print("goal not found!!!")
        return


    bfs_path, bfs_nodes = bfs(grid, start, goal, rows, cols)
    dfs_path, dfs_nodes = dfs(grid, start, goal, rows, cols)

    output_text = ""

    if bfs_path:
        output_text += "Algorithm: BFS\n"
        output_text += "Path: " + " -> ".join(str(p) for p in bfs_path) + "\n"
        output_text += "Path Length: " + str(len(bfs_path)) + "\n"
        output_text += "Nodes Explored: " + str(bfs_nodes) + "\n"
        output_text += "--------------------------------\n"

    if dfs_path:
        output_text += "Algorithm: DFS\n"
        output_text += "Path: " + " -> ".join(str(p) for p in dfs_path) + "\n"
        output_text += "Path Length: " + str(len(dfs_path)) + "\n"
        output_text += "Nodes Explored: " + str(dfs_nodes) + "\n"

    write_output("result.txt", output_text)
    print("Program ran successfully.")


if __name__ == "__main__":
    main()

