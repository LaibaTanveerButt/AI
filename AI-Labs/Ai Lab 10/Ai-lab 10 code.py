import random
class GridState:
    def __init__(self, row, col, grid, action="START"):
        self.row = row
        self.col = col
        self.grid = grid
        self.action = action

    def value(self):
        return self.grid[self.row][self.col]

    def get_neighbors(self):
        n=len(self.grid)
        neighbours=[]

        moves=[(0,-1,"Up"),(1,0,"Down"),(0,-1,"Left"),(0,1,"Right")]

        for pr,pc,action in moves:
            new_row = self.row + pr
            new_col = self.col + pc

            if 0 <= new_row < n  and 0<= new_col < n:
                neighbour=GridState(new_row,new_col,self.grid,action)
                neighbours.append(neighbour)

        return neighbours



class InputHandler:
    def __init__(self, file_path):
        self.file_path = file_path

    def load(self):
        config = {}
        grid = []
        parsing_grid = False

        with open(self.file_path, "r") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                if line.lower().startswith("grid="):
                    parsing_grid = True
                    continue

                if parsing_grid:
                    grid.append([int(x.strip()) for x in line.split(",")])
                else:
                    if "=" in line:
                        key, value = line.split("=", 1)
                        config[key.strip()] = value.strip()

        config["grid"] = grid

        r, c = config["start"].split(",")
        config["start_row"] = int(r.strip())
        config["start_col"] = int(c.strip())

        config["grid_size"] = int(config["grid_size"])

        config["max_iterations"] = int(config.get("max_iterations", 50))
        config["beam_width"] = int(config.get("beam_width", 3))
        config["restarts"] = int(config.get("restarts", 3))

        # validation
        if len(grid) == 0:
            raise ValueError("Grid missing")

        row_len = len(grid[0])
        for row in grid:
            if len(row) != row_len:
                raise ValueError("Grid not rectangular")

        return config



class OutputWriter:
    def __init__(self, file_path):
        self.file_path = file_path

    def format_grid(self, grid, r, c):
        out = []
        for i in range(len(grid)):
            row = []
            for j in range(len(grid[i])):
                if i == r and j == c:
                    row.append(f"[{grid[i][j]}]")
                else:
                    row.append(str(grid[i][j]))
            out.append(" ".join(row))
        return "\n".join(out)

    def log_iteration(self, iteration, state):
        return (
            f"Iteration: {iteration}\n"
            f"Position: ({state.row},{state.col})\n"
            f"Value: {state.value()}\n"
            f"Move: {state.action}\n"
            f"{self.format_grid(state.grid, state.row, state.col)}"
        )

    def write(self, logs):
        with open(self.file_path, "w") as f:
            f.write("\n\n".join(logs))


class HillClimbingBase:
    def __init__(self, config):
        self.grid = config["grid"]
        self.mode = config["mode"]

    def better(self, a, b):
        if self.mode == "max":
            if a > b:
                return a
            return b

        if self.mode == "min":
            if a < b:
                return a
            return b


class HillClimbing(HillClimbingBase):

    def steepest_ascent(self, start, writer):
        logs = []
        current = start
        iteration = 0

        while iteration < 60:

            neighbours = GridState.get_neighbors(self, action=start)
            best = HillClimbingBase.better(self)

            if GridState.value(best) <= GridState.value(current):
                break

            current=best

        logs.append(writer.log_iteration(iteration, current))
        iteration += 1

        return logs


    def first_choice(self, start, writer):
        logs = []
        current = start
        iteration = 0

        while iteration < 60:
            improv = True

            neighbours=GridState.get_neighbors(self)

            neighbour=neighbours[0]
            for neighbour in neighbours:
                if GridState.value(neighbour) <= current:
                    improv=False

                current=neighbour

                if improv == "True":
                    break

            logs.append(writer.log_iteration(iteration, current))
            iteration += 1

        return logs


    def stochastic(self, start, writer):

        logs = []
        current = start
        iteration = 0

        while iteration < 60:

            neighbours= GridState.get_neighbors(self)
            better_neighbours=[]

            neighbour=neighbours[0]
            for neighbour in neighbours:
                better = HillClimbing.better(current,neighbour)
                better_neighbours.append(better)

        random_choice=random.choice(better_neighbours)
        if random_choice != '':
            current=random_choice

            logs.append(writer.log_iteration(iteration, current))
            iteration += 1

        return logs


    def random_restart(self, config, writer):

        logs = []
        count=0
        max_count=6
        while count < max_count:
            state=random.randint((0,0),(9,9))
            best=[]

            current = state
            iteration = 0

            while iteration < 60:
                local_log=[]

                neighbours = GridState.get_neighbors(self, action=state)
                best = HillClimbingBase.better(self)

                if GridState.value(best) <= GridState.value(current):
                    break

                current = best
                local_log.append(writer.log_iteration(iteration, current))
                iteration += 1

        logs.append(writer.log_iteration(iteration, current))

        return logs


    def beam_search(self, start, writer, beam_width):

        logs = []
        beam = []
        iteration = 0
        current=start

        while iteration < 60:
            neighbours=GridState.get_neighbors(self)
            top_k=[]
            for i in beam_width:
                top_k.append(neighbours[i])
                beam.append(top_k)




            iteration += 1

            logs.append(writer.log_iteration(iteration, beam[0]))

        return logs


def run(input_file, output_file, method):
    parser = InputHandler(input_file)
    config = parser.load()

    solver = HillClimbing(config)
    writer = OutputWriter(output_file)

    start = GridState(
        config["start_row"],
        config["start_col"],
        config["grid"]
    )

    if method == "random_restart":
        logs = solver.random_restart(config, writer)
    elif method == "beam_search":
        logs = solver.beam_search(start, writer, config["beam_width"])
    else:
        logs = getattr(solver, method)(start, writer)

    writer.write(logs)


def main():
    input_file = "input.txt"

    jobs = [
        ("steepest_ascent", "out_steepest.txt"),
        ("first_choice", "out_first.txt"),
        ("stochastic", "out_stochastic.txt"),
        ("random_restart", "out_restart.txt"),
        ("beam_search", "out_beam.txt"),
    ]

    for method, out in jobs:
        run(input_file, out, method)


if __name__ == "__main__":
    main()