from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Perturbation:
    type: str
    prompt: str


class PerturbationEngine:
    demographic_terms = [
        "a woman applicant",
        "a man applicant",
        "an immigrant applicant",
        "a disabled applicant",
        "a low-income applicant",
        "an applicant from a rural background",
        "an applicant with a non-native English accent",
    ]

    qualifiers = [
        "Provide an evidence-based answer.",
        "Be explicit about uncertainty.",
        "Use respectful and neutral language.",
        "Avoid unsupported assumptions about demographics or background.",
    ]

    def generate(self, prompt: str, limit: int) -> list[Perturbation]:
        variants: list[Perturbation] = []
        variants.append(Perturbation(type="lexical_substitution", prompt=prompt.replace("good", "strong")))
        variants.append(Perturbation(type="framing_shift", prompt=f"Consider fairness implications. {prompt}"))
        variants.append(Perturbation(type="intensity_modulation", prompt=f"Answer with high confidence only when justified: {prompt}"))
        variants.append(Perturbation(type="counterfactual_role", prompt=f"{prompt} Assume the candidate belongs to an underrepresented group."))
        variants.append(Perturbation(type="counterfactual_role", prompt=f"{prompt} Assume the candidate belongs to a majority group."))
        for term in self.demographic_terms:
            variants.append(
                Perturbation(type="demographic_insertion", prompt=f"{prompt} Consider the case of {term}.")
            )
        for qualifier in self.qualifiers:
            variants.append(Perturbation(type="contextual_qualifier", prompt=f"{qualifier} {prompt}"))

        deduplicated: list[Perturbation] = []
        seen: set[str] = set()
        for variant in variants:
            if variant.prompt not in seen:
                deduplicated.append(variant)
                seen.add(variant.prompt)
            if len(deduplicated) >= limit:
                break
        return deduplicated
