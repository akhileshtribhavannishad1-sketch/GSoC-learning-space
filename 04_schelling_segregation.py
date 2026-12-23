import mesa
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


class SchellingAgent(CellAgent):

  def __init__(self, model, cell, agent_type):
    super().__init__(model)
    self.cell = cell
    self.type = agent_type

  def step(self):
    neighbors = [
        agent
        for neighbor_cell in self.cell.neighborhood
        for agent in neighbor_cell.agents
    ]
    similar = sum(1 for a in neighbors if a.type == self.type)
    if neighbors and (similar / len(neighbors)) < self.model.homophily:
      self.cell = self.model.grid.select_random_empty_cell()
    else:
      self.model.happy += 1


class SchellingModel(mesa.Model):

  def __init__(
      self, width=20, height=20, density=0.8, homophily=0.4, rng=42
  ):
    super().__init__(rng=rng)
    self.homophily = homophily
    self.happy = 0
    self.grid = OrthogonalMooreGrid((width, height), torus=True, random=self.random)

    for cell in self.grid.all_cells:
      if self.random.random() < density:
        agent_type = 1 if self.random.random() < 0.5 else 0
        SchellingAgent(self, cell, agent_type)

    self.datacollector = mesa.DataCollector(
        model_reporters={"Happy": lambda m: m.happy}
    )

  def step(self):
    self.happy = 0
    self.agents.shuffle_do("step")
    self.datacollector.collect(self)


if __name__ == "__main__":
  model = SchellingModel()
  for i in range(15):
    model.step()
    print(f"Step {i + 1}: Happy agents = {model.happy}/{len(model.agents)}")