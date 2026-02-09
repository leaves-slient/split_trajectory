python3 main.py data/glm47 --output output/output_with_tools --parser-format glm --reorganizer-format xml \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-source-format glm --tool-prompt-target-format xml --tool-prompt-mode prepend

python3 main.py data/glm47 --output output/output_no_tools --parser-format glm --reorganizer-format xml \
  --tool-prompt tool_prompt/glm_sample.txt --tool-prompt-target-format empty --tool-prompt-mode prepend
