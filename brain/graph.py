import os
import numpy as np
from dotenv import load_dotenv
from neuprint import Client, fetch_neurons, fetch_adjacencies, NeuronCriteria as NC
from pathlib import Path

load_dotenv()
AUTH_TOKEN = os.getenv("NEUPRINT_TOKEN")

def connect(token):
    client = Client('neuprint.janelia.org', dataset='male-cns:v1.0', token=token)
    return client

def get_neurons(client):
    visual, _ = fetch_neurons(
    NC(status='Traced',
       type=['LC4', 'LPLC2']), client=client)

    giant, _ = fetch_neurons(
    NC(status='Traced',
       type=['DNp01']), client=client)

    print(len(visual), "visual neurons")
    print(len(giant), "giant neurons")

    return visual, giant

def get_adjacencies(client, visual, giant):
    sources = visual['bodyId']
    targets = giant['bodyId']
    _, connections = fetch_adjacencies(client=client, sources=sources, targets=targets, omit_rois=True)

    print(len(connections), "connections between visual and giant neurons")
    
    return connections

def get_grid(connections):
    grid = connections.pivot_table(index='bodyId_pre', columns='bodyId_post', values='weight', fill_value=0)
    return grid

def save_brain(grid, sides):
    path = Path(__file__).parent / "brain_data.npz"
    np.savez(path, grid=grid.to_numpy(), sides=sides.to_numpy(dtype=str), fibers=grid.columns.to_numpy())
    print("saved to", path)

def get_sides(visual, grid):
    instances = visual.set_index('bodyId')['instance']
    instances = instances.loc[grid.index]
    return instances.str[-1]

if __name__ == "__main__":
    client = connect(AUTH_TOKEN)
    visual, giant = get_neurons(client)
    connections = get_adjacencies(client, visual, giant)
    grid = get_grid(connections)
    print(grid.shape)
    print(grid.head())
    print(connections.head(10))
    print(visual[['bodyId', 'type', 'instance']].head())
    sides = get_sides(visual, grid)
    print(sides.value_counts())
    print((grid > 0).sum())
    
    save_brain(grid, sides)