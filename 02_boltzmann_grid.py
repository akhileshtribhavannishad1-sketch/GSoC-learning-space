import mesa
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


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

  def move(self):
    self.cell = self.cell.neighborhood.select_random_cell()

  def give_money(self):
    cellmates = [a for a in self.cell.agents if a is not self]
    if cellmates:
      other = self.random.choice(cellmates)
      other.wealth += 1
      self.wealth -= 1

  def step(self):
    self.move()
    if self.wealth > 0:
      self.give_money()


class MoneyModel(mesa.Model):

  def __init__(self, n=50, width=10, height=10, seed=42):
    super().__init__(seed=seed)
    self.grid = OrthogonalMooreGrid((width, height), random=self.random)
    MoneyAgent.create_agents(
        self, n, self.random.choices(self.grid.all_cells.cells, k=n)
    )
    self.datacollector = mesa.DataCollector(
        model_reporters={"Gini": compute_gini},
        agent_reporters={"Wealth": "wealth"},
    )
    self.datacollector.collect(self)

  def step(self):
    self.agents.shuffle_do("step")
    self.datacollector.collect(self)


if __name__ == "__main__":
  model = MoneyModel(n=50, width=10, height=10)
  for _ in range(100):
    model.step()

  gini_df = model.datacollector.get_model_vars_dataframe()
  print("Last 5 steps Gini coefficient (inequality):")
  print(gini_df.tail())