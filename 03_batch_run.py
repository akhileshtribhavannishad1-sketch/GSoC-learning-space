import sys
import mesa
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid
import numpy as np
import pandas as pd


def compute_gini(model):
  agent_wealths = [agent.wealth for agent in model.agents]
  x = sorted(agent_wealths)
  n = len(x)
  b = sum(xi * (n - i) for i, xi in enumerate(x)) / (n * sum(x))
  return 1 + (1 / n) - 2 * b


class MoneyAgent(CellAgent):

  def __init__(self, model, cell):
    super().__init__(model)
    self.cell = cell
    self.wealth = 1

  def step(self):
    self.cell = self.cell.neighborhood.select_random_cell()
    if self.wealth > 0:
      cellmates = [a for a in self.cell.agents if a is not self]
      if cellmates:
        other = self.random.choice(cellmates)
        other.wealth += 1
        self.wealth -= 1


class MoneyModel(mesa.Model):

  def __init__(self, n=50, width=10, height=10, rng=None):
    super().__init__(rng=rng)
    self.grid = OrthogonalMooreGrid((width, height), random=self.random)
    MoneyAgent.create_agents(
        self, n, self.random.choices(self.grid.all_cells.cells, k=n)
    )
    self.datacollector = mesa.DataCollector(
        model_reporters={"Gini": compute_gini}
    )
    self.datacollector.collect(self)

  def step(self):
    self.agents.shuffle_do("step")
    self.datacollector.collect(self)


if __name__ == "__main__":
  rng = np.random.default_rng(42)
  rng_values = rng.integers(0, sys.maxsize, size=(3,)).tolist()

  results = mesa.batch_run(
      MoneyModel,
      parameters={"n": [20, 50, 100], "width": 10, "height": 10},
      rng=rng_values,
      max_steps=100,
      number_processes=1,
      data_collection_period=100,
  )
  df = pd.DataFrame(results)
  print(df.groupby("n")["Gini"].mean())