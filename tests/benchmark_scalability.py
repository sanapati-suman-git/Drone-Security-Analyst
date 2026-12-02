
import sqlite3
import time

def benchmark_database():
    connection = sqlite3.connect(":memory:")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE video_observations (
            observation_id INTEGER PRIMARY KEY,
            source_video TEXT,
            timestamp_seconds REAL,
            objects TEXT,
            scene_description TEXT
        )
    """)

    cursor.execute("""
        CREATE INDEX idx_video_time
        ON video_observations(source_video, timestamp_seconds)
    """)

    print("\nDATABASE SCALABILITY BENCHMARK")
    print("-" * 45)

    for size in [1000, 10000, 50000]:
        cursor.execute("DELETE FROM video_observations")

        records = [
            (
                i,
                "drone_sample.mp4",
                float(i),
                '["Person", "Car"]',
                "Simulated observation"
            )
            for i in range(1, size + 1)
        ]

        cursor.executemany("""
            INSERT INTO video_observations
            VALUES (?, ?, ?, ?, ?)
        """, records)

        connection.commit()

        start = time.perf_counter()

        cursor.execute("""
            SELECT *
            FROM video_observations
            WHERE source_video = ?
            AND timestamp_seconds BETWEEN ? AND ?
            ORDER BY timestamp_seconds
        """, ("drone_sample.mp4", size * 0.4, size * 0.6))

        results = cursor.fetchall()
        elapsed = time.perf_counter() - start

        print(f"Dataset size: {size:,} records")
        print(f"Records retrieved: {len(results):,}")
        print(f"Query time: {elapsed * 1000:.3f} ms")
        print("-" * 45)

    connection.close()


if __name__ == "__main__":
    benchmark_database()
