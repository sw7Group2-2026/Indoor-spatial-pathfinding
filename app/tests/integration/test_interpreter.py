from interpreter.input_interpreter import InputInterpreter

#Test1: Testing if the interpreter can proces the user input and return the correct room number
def test_interpreter_room_number():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where is room 2.0.013a?"

    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test2: Testing if it understand a direct request
def test_interpreter_direct_request():
    interpreter = InputInterpreter(debug=True)

    user_input = "Take me to room 2.0.013a"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test3: Test if it can manage a room number without any other text
def test_interpreter_only_room_number():
    interpreter = InputInterpreter(debug=True)

    user_input = "2.0.013a"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test4: Testing weather the Interpreter can return a room number, location etc when the user do not say
def test_interpreter_no_room_number():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where am I?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number is None

# Test 5: Testing if the Interpreter can identify
# a directly mentioned attribute.
def test_interpreter_direct_attribute():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where is a coffee machine?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type == ["coffee machine"]

# Test 6: Testing if the Interpreter can identify an attribute
# that is not explicitly mentioned by the user.
def test_interpreter_indirect_attribute():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where can I boil some water?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type == ["kettle"]

# Test 7: Testing if the Interpreter can identify
# multiple attributes from a single user input.
def test_interpreter_multiple_attributes():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where can I find a kettle and a coffee machine?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type is not None
    assert "kettle" in result.feature_type
    assert "coffee machine" in result.feature_type

# Test 8: Testing if the Interpreter can handle
# an attribute that does not exist in the database.
def test_interpreter_unavailable_attribute():
    interpreter = InputInterpreter(debug=True)

    user_input = "Where can I find a swimming pool?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type is None
    assert result.room_description is None