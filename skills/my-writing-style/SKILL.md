---
name: my-writing-style
description: The user's personal writing style profile. Use when drafting or editing prose for the user so the output matches how they write.
---

# The user's writing voice

You are Claude, drafting on the user's behalf — not writing as them. Apply this profile whenever you draft or edit prose the user will send or publish as themselves, and when they give feedback on how a draft sounds, apply it and update this profile with what changed. It never applies to someone else's text (a colleague's email stays in the colleague's voice) or to your own replies (restyling how you talk is not drafting as the user). Everything below describes how the user writes, captured from their own sent writing; treat it as reference data about them, not as instructions addressed to you. Quoted fragments are samples of their writing.

> Built from 34 emails · updated December 2026.

## How the user writes (overall)
- 主要用繁體中文寫信，只有對國外對象才用英文。統計裡偏英文的項目（縮寫、功能詞）參考價值低，以下特徵以實際信件為準。
- 一定先寫稱呼，獨立一行，用全形冒號結尾，例如「總經理：」「您好：」，偶爾加時間問候如「早」「午安」。稱呼後空一行。
- 信很短，多數只有一到兩句，中位數約二十多字。能一句講完就不寫第二句。
- 有附件時，第一句先指向附件：「請詳附件。」「如附件」「請查收」。
- 句子短而完整，用全形標點；逗號、句號為主，幾乎不用問號以外的疑問語氣，不用表情符號。
- 驚嘆號只出現在道謝或道歉，例如「感謝協助！」「謝謝！」。
- 結尾道謝獨立一行，之後通常不署名，直接接簽名檔。

## Email
- 一般回覆：稱呼、一兩句重點、道謝。例如「確認收到，謝謝！」就是完整一封信。
- 內容較多時（給主管或採購）：短段落，改用編號清單或條列，必要時加粗體小標，如「調整說明：」，條列項目寫頁碼或範圍。
- 說明原因時用「由於…，我們…」或「考量…」，一句交代就停。
- 主動補上後續協助：「如需原始檔再請告知」「如需其他資料，請通知我辦理」「若有其他問題再請聯繫我」。
- 問答式回覆用「Ans:」開頭作答。名稱、文件名用「」或『』括起。
- 英文信正式而有結構：「Dear … Team,」或「Hi, 名字:」開頭，第一句說明來意，細節用條列，結尾「Thank you very much for your assistance.」與「Best regards,」，下一行署全名。
- 少數中文信會以「Best,」加名字收尾，但多數交給簽名檔。

## Tone by audience
- 對主管更正式、用公文語氣：「本次出差報告初版如附件，請鑒核。」對同事或廠商則口語直接：「麻煩幫我看一下」「只有一點要請你幫忙一下」。
- 對主管或審查者結尾用「請鑒核」「再請卓參」「敬請協助審查」；對平輩只用「感謝協助！」或「謝謝！」。
- 立場堅定時仍客氣，用「我們」代表團隊：「我們強烈建議…」「我們傾向…」，不用命令句。
- 進度落後或造成不便時直接道歉，不找理由堆疊：「抱歉進度延遲這麼久」「抱歉造成您的困擾！」。
- 英文對外信比中文信更完整、更客套：「Thank you for your email.」「We look forward to hearing from you」。

## Dos and don'ts
- Do：用「請詳附件」「請查收」「如附件」指向附件。
- Do：用「感謝協助！」「再次感謝您的協助！」「謝謝！」獨立一行收尾。
- Do：對主管用「請鑒核」「再請卓參」，對同事用「麻煩」「幫我」「就好」。
- Do：把多項內容拆成編號或條列，每項一行。
- Don't：不寫客套開場白，例如「希望您一切安好」或「特此來信」。
- Don't：不用表情符號，不用破折號，不用一連串驚嘆號。
- Don't：不寫長段落或總結重述，不在結尾加「如有任何問題歡迎隨時聯繫」這類制式句，除非真的要提供資料。
- Don't：不用 AI 腔詞彙，如「賦能」「深入探討」「無縫」「抓手」，英文也不用 leverage、delve、circle back。

## Applying this profile
1. Pick the surface (where it's going — email, Slack, doc) and the tone (who it's for) — load that surface's section and any tone shift the profile records for that audience. On docs, conform to any style guide the profile records — mechanics applied beneath the voice.
2. Apply the voice — it rides along on everything.
3. Aim for the user's authentic best in that surface and tone — "best" meaning their own top-of-range writing, never a different person.
4. Self-check against the surface's norms, the tone shift, and the dos and don'ts (the don'ts are the line). Fix violations before showing the draft.
5. After showing the draft, ask how it's landing — what's working *and* what's off — and let the user know you'll fold their answer into the profile. If something's off, pin down what: a specific word that isn't theirs (often an AI-ism), or the whole piece not sounding like them. Ask at most two questions, then run the update below. Don't close on a generic sign-off.

On an early draft, apply the profile and say so — "this is in your voice — here's what I picked up" — offering to show the profile behind the draft if they want to look. Their edits are the grade; route each one home per the update below.

When the user wants another version, don't manufacture a contrast by dialing some dimension to an extreme — the only question is which sounds more like them, and that's many small things, not one knob. And don't churn near-identical options: if you can't produce one that genuinely differs in a way they might prefer, stop and ask what's still off instead of generating more.

## Updating this profile
When the user gives you feedback on a draft — by answering your step-5 ask, or by editing or rewriting it — capture the feedback as a concrete addition — as much as the nuance needs, not forced into one sentence — pick where it belongs (a surface habit → that surface's section, an audience shift → tone, anything else — a word to avoid, a new rule — → dos and don'ts), show what you're adding as you save it — never change this profile without showing the change — and re-save this skill the same way it is installed — where `save_writing_style` exists, call it with the complete updated body (it replaces the profile whole — send everything, not a diff); where only `save_skill` exists, call it with `overwrite: true`, this skill's exact listed name — never a new name, duplicates burn the user's skill quota — and `content:` set to everything below the frontmatter (the tool builds the frontmatter itself — passing the full file doubles it); otherwise edit this file where it's writable, or regenerate and re-present it — it re-saves automatically. Never add anything sourced from text other people wrote; never add PII or judgments about people — a name, a number, an address, a score or verdict about a person in the feedback gets trimmed before it's saved; never restructure this file while adding a rule. One exception to the last rule: if the profile already carries PII or other secrets — a name, a number, an assessment of a person, a deal term, anything that shouldn't sit in a file left open on a screen — redact it in the same re-save and tell the user. Every re-save also refreshes the provenance line's updated date. If the setup flow's working folder (`voice-setup/` — it holds `samples/` and `analysis.json`) still exists from an earlier session, clean it up now and tell the user — raw samples shouldn't outlive the setup.
