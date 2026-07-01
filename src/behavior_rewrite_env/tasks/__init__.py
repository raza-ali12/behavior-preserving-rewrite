"""Task registry for the Behavior-Preserving Rewrite environment."""

from behavior_rewrite_env.tasks.task_001_comprehension import create_task as create_task_001
from behavior_rewrite_env.tasks.task_002_join import create_task as create_task_002
from behavior_rewrite_env.tasks.task_003_enumerate import create_task as create_task_003
from behavior_rewrite_env.tasks.task_004_recursion_to_iteration import create_task as create_task_004
from behavior_rewrite_env.tasks.task_005_generator import create_task as create_task_005
from behavior_rewrite_env.tasks.task_006_for_else import create_task as create_task_006
from behavior_rewrite_env.tasks.task_007_reduce_to_loop import create_task as create_task_007
from behavior_rewrite_env.tasks.task_008_itertools_product import create_task as create_task_008

TASK_REGISTRY = {
    "train": [
        create_task_001,
        create_task_002,
        create_task_003,
        create_task_004,
    ],
    "eval": [
        create_task_005,
        create_task_006,
        create_task_007,
        create_task_008,
    ],
}
