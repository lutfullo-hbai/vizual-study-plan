from dataclasses import dataclass


@dataclass(frozen=True)
class LessonBundle:
    track: dict[str, object]
    module: dict[str, object]
    frontmatter: dict[str, object]
    body_mdx: str
    scene_key: str
    content_path: str
    content_hash: str
