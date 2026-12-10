#!/bin/zsh
# Queue of training runs for the expression experiments (run from research/).
set -u
run() { uv run opstate train "$@" >> runs/queue.log 2>&1; }
mkdir -p runs
run --model resnet_lite_32 --seed 0
run --model resnet_lite_32 --labels majority --seed 0
run --model resnet_lite_16 --seed 0
run --model resnet_lite_48 --seed 0
run --model mini_xception --seed 0
run --model vgg13 --seed 0
run --model resnet_lite_32 --seed 1
run --model resnet_lite_32 --seed 2
run --model resnet_lite_32 --size 48 --seed 0
run --model resnet_lite_32 --size 96 --seed 0
run --model resnet_lite_32 --balance 0 --seed 0 --name resnet_lite_32_distribution_s64_seed0_nobalance
echo "QUEUE DONE" >> runs/queue.log
