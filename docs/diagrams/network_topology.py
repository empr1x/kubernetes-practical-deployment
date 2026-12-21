"""Render the Biashara OS homelab network diagram (icon style).

Usage: python docs/diagrams/network_topology.py   (needs `diagrams==0.25.1` + graphviz)
"""
from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.storage import S3
from diagrams.k8s.compute import Pod
from diagrams.k8s.network import Ingress, Service
from diagrams.k8s.storage import PV
from diagrams.onprem.client import Client
from diagrams.onprem.network import Traefik

OUT = str(Path(__file__).with_name("network-topology"))

GRAPH = {"fontsize": "22", "bgcolor": "white", "pad": "0.6", "nodesep": "0.8", "ranksep": "1.5", "labelloc": "t"}
ZONE = {"fontsize": "14", "style": "rounded", "penwidth": "2", "labeljust": "l", "margin": "24"}

with Diagram("Biashara OS: homelab Kubernetes network topology",
             filename=OUT, outformat="png", show=False,
             direction="LR", graph_attr=GRAPH):

    client = Client("Browser / workstation\nbiasharaos.home")

    with Cluster("kubes (control plane)\nVLAN 30   192.168.30.134", graph_attr={**ZONE, "bgcolor": "#e3f2fd", "pencolor": "#1976d2"}):
        traefik = Traefik("Traefik ingress controller\n+ kubeadm API server")

    with Cluster("VLAN 50   192.168.50.0/24", graph_attr={**ZONE, "bgcolor": "#fff3e0", "pencolor": "#f57c00"}):
        with Cluster("deploy (worker)  192.168.50.172\ncontainerd + Calico, Pod net 10.244.0.0/16",
                     graph_attr={**ZONE, "bgcolor": "#fffaf3", "pencolor": "#ef6c00"}):
            ing = Ingress("Ingress\nbiasharaos.home")
            svc = Service("Service\nClusterIP :80 to :3000")
            pod = Pod("Pod biasharaos\n:3000")
            pv = PV("hostPath PV\n/var/lib/biasharaos/sqlite")

    with Cluster("s3bucket (LXC)\nVLAN 30   192.168.30.147", graph_attr={**ZONE, "bgcolor": "#e3f2fd", "pencolor": "#388e3c"}):
        minio = S3("MinIO S3 :9000\nbucket biasharaos-uploads")

    client >> Edge(label=" HTTP :80\n Host header", color="#455a64") >> traefik
    traefik >> Edge(label=" Calico IPIP", color="#455a64") >> ing
    ing >> Edge(color="#455a64") >> svc >> Edge(label=" endpoint", color="#455a64") >> pod
    pod >> Edge(label=" /app/data\n SQLite", style="dashed", color="#f9a825") >> pv
    pod >> Edge(label=" S3 PutObject :9000\n (egress NAT)", color="#388e3c", fontcolor="#2e7d32") >> minio
