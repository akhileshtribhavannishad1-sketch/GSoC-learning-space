import mesa


class MoneyAgent(mesa.Agent):
  """Har agent ke paas shuru mein 1 unit wealth hoti hai."""

  def __init__(self, model):
    super().__init__(model)
    self.wealth = 1

  def exchange(self):
    if self.wealth > 0:
      other_agent = self.random.choice(self.model.agents.to_list())
      other_agent.wealth += 1
      self.wealth -= 1


class MoneyModel(mesa.Model):
  """N agents ka simulation model."""

  def __init__(self, n=50):
    super().__init__()
    MoneyAgent.create_agents(model=self, n=n)

  def step(self):
    self.agents.shuffle_do("exchange")


if __name__ == "__main__":
  model = MoneyModel(n=50)
  for _ in range(100):
    model.step()

  wealths = sorted([agent.wealth for agent in model.agents], reverse=True)
  print("100 steps ke baad top 10 richest agents:", wealths[:10])
  print("Total wealth (50 hi rehni chahiye):", sum(wealths))