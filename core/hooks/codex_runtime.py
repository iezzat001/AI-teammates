"""Codex CLI model selection for the CTO and task cards."""
import json
import os
import subprocess
import verda

# The OpenAI-only team keeps its original tier defaults.
ROUTES = {
    "cto": ("gpt-6.2-astra", "xhigh"),
    "mechanical": ("gpt-6-luna", "low"),
    "standard": ("gpt-6.2-sol", "medium"),
    "hard": ("gpt-6.2-sol", "high"),
}


def executable():
    return os.environ.get("AI_TEAMMATES_CODEX_BIN") or "codex"


def route(tier):
    if tier not in ROUTES:
        raise ValueError("choose a Codex route from " + ", ".join(ROUTES))
    return ROUTES[tier]


def configured_cto(config=None):
    import _config
    config = _config.load() if config is None else config
    model, effort = route("cto")
    cfg = config.get("cto") or {}
    if worker_provider(config) == "verda":
        model = verda.CTO
    model = cfg.get("model") or model
    if not isinstance(model, str) or verda.provider_for(model) != "openai":
        raise ValueError("The CTO needs an OpenAI model.")
    return model, cfg.get("effort") or effort


def worker_provider(cfg=None):
    import _config
    provider = (_config.load() if cfg is None else cfg).get("worker_provider", "openai")
    if provider not in ("openai", "verda"):
        raise ValueError("Unknown worker_provider. Choose openai or verda.")
    return provider


def card_route(data, spec=None, *, free=False):
    import _config
    tier = data.get("tier") or "standard"
    if tier not in ("mechanical", "standard", "hard"):
        raise ValueError(f"unknown card tier: {tier}")
    default, effort = route(tier)
    override = data.get("model")
    if isinstance(override, str) and override.startswith("claude-"):
        # Cards written before the provider change keep their tier and historical runs.
        override = None
    cfg = _config.load()
    if worker_provider(cfg) == "verda":
        name = data.get("seat")
        if spec is None and name and name not in verda.SEATS:
            import seat
            spec = seat.load_agents().get(name)
        model, effort = verda.route(name, tier, spec)
        if override is not None and override != model:
            raise ValueError(f"Card model conflicts with the Verda route. Remove the override or use {model}.")
        return model, effort
    if free:
        default = (spec or {}).get("model") or default
    else:
        default = (cfg.get("seat_models") or {}).get(tier, default)
    model = override or default
    if not isinstance(model, str) or not model.strip():
        raise ValueError("the card model must be a nonempty model ID")
    if verda.provider_for(model) == "verda":
        raise ValueError("Enable the Verda team with cto setup --verda before routing cards to Verda.")
    return model, effort


def verify_worker(model, effort):
    if verda.provider_for(model) == "verda":
        if effort not in ("low", "high"):
            raise ValueError("Unsupported Verda reasoning effort")
        verda.verify([model])
    else:
        verify(model, effort, catalog())


def catalog():
    try:
        p = subprocess.run([executable(), "debug", "models"], capture_output=True,
                           env={k: v for k, v in os.environ.items() if k != verda.KEY},
                           stdin=subprocess.DEVNULL, text=True, timeout=30, check=True)
        rows = json.loads(p.stdout)["models"]
        return {m["slug"]: {level["effort"] for level in m["supported_reasoning_levels"]}
                for m in rows}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"Cannot read the model catalog from {executable()} debug models. "
                         "Check the CLI version and sign-in, or set AI_TEAMMATES_CODEX_BIN.") from exc


def verify(model, effort, models):
    if effort not in models.get(model, set()):
        raise ValueError(f"{executable()} does not list {model} with {effort} reasoning. "
                         "Set AI_TEAMMATES_CODEX_BIN to a CLI that lists this route.")


def show_route(argv):
    import argparse
    from pathlib import Path
    import card

    parser = argparse.ArgumentParser(prog="seat.py route")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("tier", nargs="?", choices=tuple(ROUTES))
    source.add_argument("--card", metavar="ID")
    parser.add_argument("--seat", metavar="NAME")
    parser.add_argument("--verify", action="store_true", help="check the selected provider's model catalog")
    args = parser.parse_args(argv)
    if args.seat and (args.card or args.tier == "cto"):
        parser.error("--seat applies to worker tiers only")
    if args.card is None:
        model, effort = configured_cto() if args.tier == "cto" else card_route({"tier": args.tier, "seat": args.seat})
    else:
        if Path(args.card).name != args.card:
            parser.error("supply a card ID")
        data = card.load(args.card)
        if not isinstance(data, dict):
            raise ValueError("the card must be a JSON object")
        model, effort = card_route(data)
    if args.verify:
        if args.tier == "cto":
            verify(model, effort, catalog())
        else:
            verify_worker(model, effort)
    print(model, effort)
