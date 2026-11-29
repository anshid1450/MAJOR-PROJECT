import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

os.makedirs('project_report/figures', exist_ok=True)

def render_code_card(code_text, title, output_path):
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    ax.set_facecolor('#0f172a')
    fig.patch.set_facecolor('#0f172a')
    ax.axis('off')
    
    # Title bar
    ax.text(0.03, 0.94, f"●  ●  ●   {title}", color="#94a3b8", fontsize=10, family="monospace", va="top")
    
    # Code content
    ax.text(0.03, 0.85, code_text, color="#f8fafc", fontsize=8.5, family="monospace", va="top",
            linespacing=1.35)
    
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"Created {output_path}")

code_registry = """# CyberSentinel AI: Approved Check Registry & Async Semaphore Controller
class CheckRegistry:
    def __init__(self, max_concurrent: int = 4):
        self._registry: Dict[str, BaseCheck] = {}
        self.semaphore = asyncio.Semaphore(max_concurrent)

    def register(self, probe_id: str, probe_cls: Type[BaseCheck]):
        self._registry[probe_id] = probe_cls()

    async def execute_probe(self, probe_id: str, target: TargetScope) -> CheckResult:
        async with self.semaphore:
            probe = self._registry[probe_id]
            logger.info(f"[PROBE START] {probe_id} against {target.url}")
            result = await probe.run(target)
            return self._normalize_evidence(result)

# Core 12 Probes Registered: TLS, Headers, Cookies, Exposure, DNS, SSRF, SQLi..."""

code_safety = """# CyberSentinel AI: Strict SSRF & Private IP Guardrail Enforcement
BLOCKED_RANGES = [
    ipaddress.ip_network("127.0.0.0/8"),     # Loopback addresses
    ipaddress.ip_network("10.0.0.0/8"),      # RFC 1918 Private Class A
    ipaddress.ip_network("172.16.0.0/12"),   # RFC 1918 Private Class B
    ipaddress.ip_network("192.168.0.0/16"),  # RFC 1918 Private Class C
    ipaddress.ip_network("169.254.0.0/16"),  # Link-Local & AWS/Cloud Metadata
]

def validate_target_safety(hostname: str, allow_local: bool = False) -> str:
    resolved_ips = socket.getaddrinfo(hostname, None)
    for res in resolved_ips:
        ip = ipaddress.ip_address(res[4][0])
        if not allow_local and any(ip in net for net in BLOCKED_RANGES):
            raise SecurityScopeViolation(f"SSRF Alert: Target {hostname} resolves to private {ip}")
    return resolved_ips[0][4][0]"""

if __name__ == '__main__':
    render_code_card(code_registry, "backend/app/agent/registry.py (Check Registry & Concurrency)", "project_report/figures/fig_code_registry.png")
    render_code_card(code_safety, "backend/app/core/safety.py (SSRF Defense & IP Scope Guardrails)", "project_report/figures/fig_code_safety.png")
