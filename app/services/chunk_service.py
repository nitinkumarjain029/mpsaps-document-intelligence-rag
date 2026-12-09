


# def split_text_into_chunks(
#     text: str,
#     chunk_size: int = 600,
#     chunk_overlap: int = 100,
# ) -> list[str]:
#     """Split text into chunks with a small overlap."""

#     if not text or not text.strip():
#         raise ValueError("Text cannot be empty.")

#     if chunk_size <= 0:
#         raise ValueError("chunk_size must be greater than 0.")

#     if chunk_overlap < 0 or chunk_overlap >= chunk_size:
#         raise ValueError(
#             "chunk_overlap must be >= 0 and smaller than chunk_size."
#         )

#     text = text.strip()
#     chunks = []
#     start = 0

#     while start < len(text):
#         end = min(start + chunk_size, len(text))
#         chunks.append(text[start:end])

#         if end == len(text):
#             break

#         start = end - chunk_overlap

#     return chunks



import re


def split_text_into_chunks(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[str]:
    if not text or not text.strip():
        return []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be >= 0 and smaller than chunk_size."
        )

    text = re.sub(r"[ \t]+", " ", text.replace("\r", "\n"))
    text = re.sub(r"\n+", "\n", text).strip()

    # Sentence aur newline boundaries par text split karo.
    segments = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+|\n", text)
        if part.strip()
    ]

    # Bahut lambi sentence ko word boundaries par split karo.
    units = []

    for segment in segments:
        if len(segment) <= chunk_size:
            units.append(segment)
            continue

        words = segment.split()
        piece = ""

        for word in words:
            if len(word) > chunk_size:
                if piece:
                    units.append(piece)
                    piece = ""

                for start in range(0, len(word), chunk_size):
                    units.append(word[start : start + chunk_size])
                continue

            candidate = f"{piece} {word}".strip()

            if len(candidate) <= chunk_size:
                piece = candidate
            else:
                if piece:
                    units.append(piece)
                piece = word

        if piece:
            units.append(piece)

    chunks = []
    current = ""

    for unit in units:
        candidate = f"{current}\n{unit}".strip() if current else unit

        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            chunks.append(current)

        # Overlap ko complete-word boundary se lo.
        overlap = ""
        if chunk_overlap:
            tail = current[-chunk_overlap:]

            if len(current) > chunk_overlap and " " in tail:
                tail = tail.split(" ", 1)[1]

            overlap = tail.strip()

        # Overlap aur next unit size limit cross karein to
        # overlap skip karo; chunk size compromise mat karo.
        if overlap and len(overlap) + 1 + len(unit) <= chunk_size:
            current = f"{overlap}\n{unit}"
        else:
            current = unit

    if current:
        chunks.append(current)

    return chunks
