"""
Five-stage personalized study pack workflow using Groq.

Stages:
1. Planning
2. Content generation
3. Assessment
4. Quality review
5. Refinement, with a bounded review/refinement loop
"""

import time
from typing import Callable, Dict, Any, Optional

from groq import Groq


class WorkflowError(Exception):
    """Raised when an AI workflow stage cannot complete."""


class StudyPackWorkflow:
    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-oss-20b",
        max_review_cycles: int = 2,
        max_retries: int = 2,
    ):
        if not api_key or not api_key.strip():
            raise WorkflowError("A valid Groq API key is required.")

        self.client = Groq(api_key=api_key, timeout=90.0)
        self.model = model
        self.max_review_cycles = max(1, min(int(max_review_cycles), 2))
        self.max_retries = max(0, int(max_retries))
        self.workflow_log = []

    def _log(self, message: str):
        self.workflow_log.append(message)

    def _call_agent(
        self,
        agent_name: str,
        system_prompt: str,
        context: str,
        temperature: float = 0.3,
    ) -> str:
        """Call Groq with bounded retries and validate non-empty output."""
        last_error = None

        for attempt in range(self.max_retries + 1):
            try:
              response = self.client.chat.completions.create(
    model=self.model,
    temperature=temperature,
    max_tokens=max_tokens,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": context},
    ],
)
                # Review Agent
return self._call_agent(
    "Review Agent", prompt, context,
    temperature=0.2,
    max_tokens=900,
)
# Refinement Agent
return self._call_agent(
    "Refinement Agent", prompt, context,
    temperature=0.25,
    max_tokens=3000,
)

                output = response.choices[0].message.content
                if not output or not output.strip():
                    raise ValueError("The model returned an empty response.")

                self._log(f"{agent_name}: completed successfully.")
                return output.strip()

            except Exception as exc:
                last_error = exc
                self._log(
                    f"{agent_name}: attempt {attempt + 1} failed: "
                    f"{type(exc).__name__}"
                )
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))

        raise WorkflowError(
            f"{agent_name} failed after {self.max_retries + 1} attempts. "
            f"Last error: {last_error}"
        )

    def _compact_text(self, text, max_chars=4000):
    """Limit context size before sending it to Groq."""
    if not text:
        return "Not available."

    text = text.strip()

    if len(text) > max_chars:
        return (
            text[:max_chars]
            + "\n\n[Context shortened to fit the model token budget.]"
        )

    return text
    def planning_agent(self, topic, learner_profile, source_material):
        prompt = """
You are the Planning Agent in a personalized educational AI workflow.

Create a study blueprint based on the topic, learner profile, goals, and source.
Include:
1. Learner needs and clearly labeled assumptions
2. Measurable learning objectives
3. Ordered topics and subtopics
4. Prerequisites and difficult concepts
5. Recommended explanations and examples
6. Assessment coverage plan
7. Suggested revision schedule

Prioritize supplied learning material. Do not invent personal information.
Use clear Markdown.
"""
        context = f"""
TOPIC:
{topic}

LEARNER PROFILE:
{learner_profile}

SOURCE MATERIAL:
{source_material or "No source material supplied."}

Create the personalized study plan.
"""
        return self._call_agent("Planning Agent", prompt, context)

    def content_agent(self, topic, learner_profile, source_material, plan):
        prompt = """
You are the Content Generation Agent.

Follow the planning agent's learning objectives and sequence. Produce:
1. Topic overview
2. Detailed study notes by subtopic
3. Important terms and definitions
4. Worked examples or practical applications
5. Common misconceptions
6. Memory tips
7. Concise chapter summary

Adapt vocabulary and depth to the learner profile. Prioritize supplied source
material. Do not fabricate references or citations. Flag uncertain claims.
"""
        context = f"""
TOPIC: {topic}

LEARNER PROFILE:
{learner_profile}

SOURCE MATERIAL:
{source_material or "No source material supplied."}

PLANNING AGENT OUTPUT:
{plan}

Generate the teaching content.
"""
        return self._call_agent("Content Agent", prompt, context, 0.4)

    def assessment_agent(
        self, topic, learner_profile, plan, content, flashcard_count, question_count
    ):
        prompt = f"""
You are the Assessment Agent.

Create exactly {flashcard_count} flashcards and {question_count} multiple-choice
questions. Base them on the learning objectives and generated study content.

Requirements:
- Match the learner's education level.
- Cover objectives proportionally.
- Include recall, understanding, and application.
- Give each MCQ exactly four options and one defensible correct answer.
- Include a concise explanation for each answer.
- Avoid trick questions and ambiguous wording.

Use this format:

## Flashcards
### Card 1
**Question:** ...
**Answer:** ...

## Practice Quiz
### Question 1
A. ...
B. ...
C. ...
D. ...

## Answer Key and Explanations
1. **Correct answer: [letter]** — explanation.
"""
        context = f"""
TOPIC:
{topic}

LEARNER PROFILE:
{learner_profile}

STUDY PLAN:
{plan}

LEARNING CONTENT:
{content}

Generate the assessment.
"""
        return self._call_agent("Assessment Agent", prompt, context, 0.25)

    def review_agent(
        self, topic, learner_profile, source_material, plan, content, assessment
    ):
        prompt = """
You are the Quality Review Agent. Audit the supplied study pack and assessment.

Check:
1. Learning objective coverage
2. Consistency with source material
3. Factual plausibility and unsupported claims
4. Clarity and learner-level suitability
5. Missing topics and unnecessary repetition
6. Flashcard usefulness and answer clarity
7. Whether each MCQ has exactly one defensible answer
8. Whether the answer key matches the quiz
9. Whether explanations support the selected answers

Return:
## Quality Score
Give a score from 1 to 10.
## Strengths
## Issues to Fix
List actionable corrections, identifying affected sections.
## Assessment Validation
## Recommendation
State whether refinement is needed.

Do not claim external fact-checking. Flag claims that cannot be verified
from the supplied material.
"""
        context = context = f"""
TOPIC:
{topic}

LEARNER PROFILE:
{learner_profile}

SOURCE MATERIAL:
{self._compact_text(source_material, 2000)}

PLANNING OUTPUT:
{self._compact_text(plan, 2500)}

CONTENT:
{self._compact_text(content, 5000)}

ASSESSMENT:
{self._compact_text(assessment, 5000)}

Review the materials for quality, missing objectives,
unclear explanations, and assessment consistency.

Return a concise review with:
1. Quality score out of 10.
2. Main strengths.
3. Most important problems.
4. Specific corrections required.
5. Assessment validation.
"""

Audit the materials and give actionable feedback.
"""
        return self._call_agent("Review Agent", prompt, context, 0.2)

    def refinement_agent(
        self,
        topic,
        learner_profile,
        source_material,
        plan,
        content,
        assessment,
        review,
        previous_final="",
    ):
        prompt = """
You are the Refinement Agent.

Produce the final complete, polished study pack. Apply the review feedback.
Preserve correct information and improve weak sections. Ensure quiz answers
and explanations match their questions. Do not claim external verification.
Flag remaining uncertainty.

Structure:
# Personalized Study Pack: [Topic]
## Personalized Learning Roadmap
## Learning Objectives
## Study Notes
## Key Terms and Definitions
## Examples and Memory Aids
## Flashcards
## Practice Quiz
## Answer Key and Explanations
## Suggested Study Schedule
## Final Revision Checklist

Make the result self-contained and suitable for student revision.
"""
        context = f"""
context = f"""
TOPIC:
{topic}

LEARNER PROFILE:
{learner_profile}

SOURCE MATERIAL:
{self._compact_text(source_material, 2000)}

STUDY PLAN:
{self._compact_text(plan, 2500)}

CONTENT:
{self._compact_text(content, 5000)}

ASSESSMENT:
{self._compact_text(assessment, 5000)}

REVIEW FEEDBACK:
{self._compact_text(review, 2500)}

PREVIOUS FINAL DRAFT:
{self._compact_text(previous_final, 5000)}

Apply the review feedback and generate the complete
final personalized study pack.
"""

Apply the feedback and create the complete final study pack.
"""
        return self._call_agent("Refinement Agent", prompt, context, 0.25)

    @staticmethod
    def _extract_score(review: str) -> Optional[int]:
        """
        Extract a score from common reviewer formats.
        Returns None if no score can be parsed.
        """
        import re

        patterns = [
            r"quality\s+score\s*[:\-]\s*(\d{1,2})\s*/\s*10",
            r"overall\s+quality\s*[:\-]\s*(\d{1,2})\s*/\s*10",
            r"score\s*[:\-]\s*(\d{1,2})\s*/\s*10",
            r"quality\s+score\s*[:\-]\s*(\d{1,2})",
            r"overall\s+quality\s*[:\-]\s*(\d{1,2})",
        ]
        for pattern in patterns:
            match = re.search(pattern, review, flags=re.IGNORECASE)
            if match:
                score = int(match.group(1))
                if 0 <= score <= 10:
                    return score
        return None

    def generate_study_pack(
        self,
        topic: str,
        learner_profile: Dict[str, Any],
        source_material: str = "",
        flashcard_count: int = 10,
        question_count: int = 10,
        on_stage: Optional[Callable[[str, int], None]] = None,
    ) -> Dict[str, Any]:
        """Run agents sequentially and pass context between all stages."""
        self.workflow_log = []

        def notify(label, percent):
            if on_stage:
                on_stage(label, percent)

        try:
            notify("Stage 1/5: Planning Agent", 10)
            plan = self.planning_agent(topic, learner_profile, source_material)

            notify("Stage 2/5: Content Generation Agent", 28)
            content = self.content_agent(
                topic, learner_profile, source_material, plan
            )

            notify("Stage 3/5: Assessment Agent", 46)
            assessment = self.assessment_agent(
                topic,
                learner_profile,
                plan,
                content,
                flashcard_count,
                question_count,
            )

            review = ""
            final_pack = ""
            score = None
            cycles_used = 0

            for cycle in range(1, self.max_review_cycles + 1):
                notify(
                    f"Stage 4/5: Quality Review Agent — cycle {cycle}",
                    min(55 + (cycle - 1) * 15, 80),
                )
                review = self.review_agent(
                    topic,
                    learner_profile,
                    source_material,
                    plan,
                    content,
                    assessment,
                )
                score = self._extract_score(review)
                cycles_used = cycle

                notify(
                    f"Stage 5/5: Refinement Agent — cycle {cycle}",
                    min(70 + (cycle - 1) * 15, 90),
                )
                final_pack = self.refinement_agent(
                    topic,
                    learner_profile,
                    source_material,
                    plan,
                    content,
                    assessment,
                    review,
                    previous_final=final_pack,
                )

                # A high score ends the loop. If the score cannot be parsed,
                # run the configured bounded number of cycles rather than
                # assuming the pack has passed review.
                if score is not None and score >= 8:
                    self._log(
                        f"Review score {score}/10 reached the acceptance threshold."
                    )
                    break

                if cycle < self.max_review_cycles:
                    self._log(
                        f"Review score {score if score is not None else 'unavailable'}; "
                        "starting another review/refinement cycle."
                    )

            if score is None:
                self._log(
                    "Warning: reviewer score could not be parsed; inspect review output."
                )

            self._log("Workflow completed.")
            notify("Workflow completed", 100)

            return {
                "plan": plan,
                "content": content,
                "assessment": assessment,
                "review": review,
                "final_pack": final_pack,
                "review_score": score if score is not None else "Not parsed",
                "review_cycles": cycles_used,
                "workflow_log": list(self.workflow_log),
            }

        except WorkflowError:
            raise
        except Exception as exc:
            raise WorkflowError(
                f"Unexpected workflow error: {type(exc).__name__}: {exc}"
            ) from exc
