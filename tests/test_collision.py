from game.systems.collision_system import circle_collide, distance_sq, SpatialGrid


def test_circle_collide_true_when_overlapping():
    assert circle_collide(0, 0, 10, 5, 0, 10) is True


def test_circle_collide_false_when_far_apart():
    assert circle_collide(0, 0, 5, 100, 100, 5) is False


def test_circle_collide_true_when_exactly_touching():
    # distance == sum of radii -> touching counts as colliding
    assert circle_collide(0, 0, 5, 10, 0, 5) is True


def test_distance_sq_matches_pythagorean_theorem():
    assert distance_sq(0, 0, 3, 4) == 25


def test_spatial_grid_query_finds_nearby_objects():
    grid = SpatialGrid(cell_size=50.0)
    grid.insert("near", 10, 10)
    grid.insert("far", 1000, 1000)

    results = list(grid.query_nearby(0, 0, 40))
    assert "near" in results
    assert "far" not in results


def test_spatial_grid_clear_removes_all_entries():
    grid = SpatialGrid(cell_size=50.0)
    grid.insert("obj", 0, 0)
    grid.clear()
    assert list(grid.query_nearby(0, 0, 100)) == []
