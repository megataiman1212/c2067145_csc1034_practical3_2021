import random
import sys
import os
import time
import argparse
from progress import Progress

def load_graph(args):
    """Load graph from text file

    Parameters:
    args -- arguments named tuple

    Returns:
    A dict mapling a URL (str) to a list of target URLs (str).
    """
    # Create an empty dictionary to store target URLs (as nodes)
    dictionary = {}
    # Iterate through the file line by line
    for line in args.datafile:
        # And split each line into two URLs (line.split splits the line between URLs in school_web.txt into node and target)
        # Tells python that the line in between URLs is split into node and targey
        node, target = line.split()
        # Checks if the URL is in the current dictionary keys, if true, append target to the current values
        if node is dictionary.keys():
            dictionary[node].append(target)
        # Else, a new pair is made with the current node and target
        else:
            dictionary[node] = [target]
    return dictionary


def print_stats(graph):
        """Print number of nodes and edges in the given graph"""
        # Count the length/characters of the graph
        nodes = len(graph)
        edges = 0
        for targetURLs in graph.values():
            edges = edges + len(targetURLs)

        # Prints stats of the lengths of nodes/ edges
        print(f'Nodes: ', nodes)
        print(f'Edges: ', edges)

def stochastic_page_rank(graph, args):
    """Stochastic PageRank estimation

    Parameters:
    graph -- a graph object as returned by load_graph()
    args -- arguments named tuple

    Returns:
    A dict that assigns each page its hit frequency

    This function estimates the Page Rank by counting how frequently
    a random walk that starts on a random node will after n_steps end
    on each node of the given graph.
    """
    # List out nodes as a list
    nodes = list(graph.keys())
    # Create an empty dictionary for nodes and hitcount
    hitcount = {}

    # Create a loop for nodes in nodes, starting the dictionary value with 0
    for node in nodes:
        hitcount[node] = 0

    # Select a random node, and store it in 'nodes' variable
    for repetition in range(args.repeats):
        current_node = random.choice(nodes)

    # Select random node from target nodes in txt file
    for step in range(args.step):
        current_node = random.choice(graph[current_node])
        hitcount[current_node] += 1/args.repeats
    return hitcount

def distribution_page_rank(graph, args):
    """Probabilistic PageRank estimation

    Parameters:
    graph -- a graph object as returned by load_graph()
    args -- arguments named tuple

    Returns:
    A dict that assigns each page its probability to be reached

    This function estimates the Page Rank by iteratively calculating
    the probability that a random walker is currently on any node.
    """
    # Obtain a list of all source nodes
    nodes = list(graph.keys())
    # Create a dictionary to store probablity and all source nodes
    node_prob = {}
    # Create a loop to assign each node to default probability value
    node_prob[node] = 1/len(nodes)
    for step in range(args.steps):
        # Create a dictionary to store next nodes and probabilities
        next_prob = {}
        # Assign node probability as 0
        for node in nodes:
            next_prob[node] = 0

        for node in nodes:
            # Acquire targets from nodes and calculate p
            targets = graph[node]
            p = node_prob[node]/len(targets)

        # From current nodes, loop through each URL and update node probability
        for outURL in targets:
            next_prob[outURL] += p

        node_prob = next_prob
    return node_prob





parser = argparse.ArgumentParser(description="Estimates page ranks from link information")
parser.add_argument('datafile', nargs='?', type=argparse.FileType('r'), default=sys.stdin,
                    help="Textfile of links among web pages as URL tuples")
parser.add_argument('-m', '--method', choices=('stochastic', 'distribution'), default='stochastic',
                    help="selected page rank algorithm")
parser.add_argument('-r', '--repeats', type=int, default=1_000_000, help="number of repetitions")
parser.add_argument('-s', '--steps', type=int, default=100, help="number of steps a walker takes")
parser.add_argument('-n', '--number', type=int, default=20, help="number of results shown")


if __name__ == '__main__':
    args = parser.parse_args()
    algorithm = distribution_page_rank if args.method == 'distribution' else stochastic_page_rank

    graph = load_graph(args)

    print_stats(graph)

    start = time.time()
    ranking = algorithm(graph, args)
    stop = time.time()
    time = stop - start

    top = sorted(ranking.items(), key=lambda item: item[1], reverse=True)
    sys.stderr.write(f"Top {args.number} pages:\n")
    print('\n'.join(f'{100*v:.2f}\t{k}' for k,v in top[:args.number]))
    sys.stderr.write(f"Calculation took {time:.2f} seconds.\n")
