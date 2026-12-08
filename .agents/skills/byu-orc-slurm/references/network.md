# Network access on login and compute nodes

Login nodes can access the Internet without the compute-node proxy, so use them
for most downloads when practical. Compute nodes have an available proxy, but
it is slow and examines traffic, including decrypting TLS content for antivirus
scanning. Avoid large downloads through the proxy when possible: downloading on
a login node or before the job avoids tying up an expensive allocation.

`module load http_proxy` sets the relevant proxy environment variables. Apart
from minimal testing, load it only inside a job that needs it; do not use it on
login nodes, where it is unnecessary and slow. Follow any current ORC network
and software-download policies, and treat proxied traffic as inspected rather
than assuming end-to-end confidentiality through the proxy.
