def map_to_wheelchair_command(jaw_label):
    """
    Converts jaw gesture label to wheelchair-style command.

    Returns:
        command_name: text command
        linear_speed: forward/backward speed
        angular_speed: turning speed
    """

    if jaw_label == "OPEN":
        return "FORWARD", 0.25, 0.0

    if jaw_label == "LEFT":
        return "TURN LEFT", 0.0, 0.35

    if jaw_label == "RIGHT":
        return "TURN RIGHT", 0.0, -0.35

    return "STOP", 0.0, 0.0