from pipelines import (
    sprint_velocity_report,
    developer_productivity_report,
    sprint_analytics_facet
)

print("\n========== PIPELINE A ==========\n")

for sprint in sprint_velocity_report():
    print(sprint)

print("\n========== PIPELINE B ==========\n")

for developer in developer_productivity_report():
    print(developer)

print("\n========== PIPELINE C ==========\n")

facet_results = sprint_analytics_facet()

print(facet_results)