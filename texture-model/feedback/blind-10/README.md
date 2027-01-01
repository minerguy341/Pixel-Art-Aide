# Blind test 10: our round 12 and a public model

Page: https://claude.ai/artifact/5MD3VoYMEVyKrXqu9UdhDD (private to the project owner). Ten names, one picture from our round 12 and one from
[Minecraft Item 16px](https://huggingface.co/yuuki14202028/minecraft-item-16px) for each, in mixed order. Names and models are hidden. Same question as before: would this pass as a Minecraft texture?

Names and seed (4127) were written into the plan before any picture was made. Nothing is picked by eye. One rule was added after the first pictures and before any score: less than 10% empty pixels means the next
seed. It replaced four pictures of the public model (emerald pickaxe, iron key, teapot, guitar; seed 4128) and none of ours.

`key.b64` is the answer key. It leaves the public model's pictures out on purpose: that model learned from mod icons whose artists did not consent, so its pictures stay out of this repository.

Scored on 1 January 2027 (UTC). `scores.jsonl` has the owner's scores and notes. The findings are in `../../BLOCK-TRAINING-PLAN.md`, under "Blind test 10, result".
