#!/usr/bin/env python3
"""
Run the Bookkeeper & Controller financial agent to generate a credit memo for Microsoft.

Usage:
    ANTHROPIC_API_KEY=<your-key> python3 run_financial_agent.py

The script reads the agent system prompt from finance-bookkeeper-controller.md
and calls claude-opus-4-7 with adaptive thinking to produce the credit memo,
saving output to outputs/credit_memo_microsoft.md.
"""

import pathlib
import sys

import anthropic

AGENT_MD = pathlib.Path(__file__).parent / "finance-bookkeeper-controller.md"
OUTPUT_FILE = pathlib.Path(__file__).parent / "outputs" / "credit_memo_microsoft.md"

USER_PROMPT = """
Generate a complete, professional credit memo for the following transaction:

**Vendor / Issuer**: Acme Corp (us)
**Customer**: Microsoft Corporation
**Original Invoice**: INV-2024-0312, dated March 12, 2024
**Original Invoice Amount**: $48,750.00 USD
**Reason for Credit**: Partial service cancellation — Microsoft cancelled 15 seats of the
annual SaaS subscription mid-term (effective April 1, 2024). Per our contract,
cancelled seats receive a pro-rata refund for the remaining 9 months of the 12-month term.

Calculation:
- Per-seat annual price: $3,250.00
- Seats cancelled: 15
- Remaining months: 9 of 12
- Credit amount: 15 × $3,250.00 × (9/12) = $36,562.50

Include all standard credit memo fields (credit memo number, date, original invoice reference,
line items, tax treatment, GL coding, and net balance due), plus any notes on how the credit
will be applied (applied against open AR balance or refunded if no open invoices).

Format the output as a polished markdown document that could be printed or attached to an email.
""".strip()


def main() -> None:
    system_prompt = AGENT_MD.read_text()

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from environment

    print("Calling claude-opus-4-7 with Bookkeeper & Controller agent …", flush=True)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=system_prompt,
        messages=[{"role": "user", "content": USER_PROMPT}],
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        message = stream.get_final_message()

    credit_memo_text = "".join(
        block.text for block in message.content if block.type == "text"
    )

    OUTPUT_FILE.write_text(credit_memo_text)
    print(f"\n\nCredit memo saved to: {OUTPUT_FILE}", flush=True)
    print(
        f"Tokens used — input: {message.usage.input_tokens}, output: {message.usage.output_tokens}"
    )


if __name__ == "__main__":
    main()
