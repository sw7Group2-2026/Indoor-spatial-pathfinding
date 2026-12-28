from database.supa_db_handler import SupaDatabaseHandler
from interpreter.input_interpreter import InputInterpreter
from unittest.mock import patch

#Test1: Testing if the interpreter can proces the user input and return the correct room number
def test_interpreter_room_number():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where is room 2.0.013a?"

    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test2: Testing if it understand a direct request
def test_interpreter_direct_request():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Take me to room 2.0.013a"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test3: Test if it can manage a room number without any other text
def test_interpreter_only_room_number():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "2.0.013a"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number == "2.0.013a"

#Test4: Testing weather the Interpreter can return a room number, location etc when the user do not say
def test_interpreter_no_room_number():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where is the nearest kitchen?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_number is None

# Test 5: Testing if the Interpreter can identify
# a directly mentioned attribute.
def test_interpreter_direct_attribute():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where is a coffee machine?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type == ["coffee machine"]

# Test 6: Testing if the Interpreter can identify an attribute
# that is not explicitly mentioned by the user.
def test_interpreter_indirect_attribute():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I boil some water?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type == ["kettle"]

# Test 7: Testing if the Interpreter can identify
# multiple attributes from a single user input.
def test_interpreter_multiple_attributes():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I find a kettle and a coffee machine?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type is not None
    assert "kettle" in result.feature_type
    assert "coffee machine" in result.feature_type

# Test 8: Testing if the Interpreter can handle
# an attribute that does not exist in the database.
def test_interpreter_unavailable_attribute():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I find a swimming pool?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type is None
    assert result.room_description is None


# Test 9: Testing if the Interpreter can identify a room
# description based on the user's intention.
def test_interpreter_implicit_room_description():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I buy some lunch?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.room_description is not None
    assert "canteen" in result.room_description


# Test 10: Testing if the Interpreter can identify a feature
# based on the user's intention.
def test_interpreter_implicit_feature():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I borrow a book?"
    result = interpreter.query(user_input)

    print("\nEnd result:", result)

    assert result.feature_type is not None
    assert "library" in result.feature_type

# Test integration between first LLM layer and ChromaDB
def test_interpreter_single_attribute_retrieval():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where is a coffee machine?"

    # Get attributes from the first LLM
    structured_output = interpreter._initial_LLM(user_input)
    attributes = structured_output.get("attributes")

    print("\nExtracted attributes:", attributes)

    # Check if the LLM found the correct attribute
    assert attributes is not None
    assert "coffee machine" in attributes

    # Pass attributes to ChromaDB
    candidates = interpreter._chromaDB(attributes)

    print("\nRetrieved candidates:", candidates)

    # Check if coffee machine is found as a feature
    assert ("coffee machine", "feature") in candidates

# Test retrieval of multiple attributes
def test_interpreter_multiple_attribute_retrieval():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I find a kettle and a coffee machine?"

    # Get attributes from the first LLM
    structured_output = interpreter._initial_LLM(user_input)
    attributes = structured_output.get("attributes")

    print("\nExtracted attributes:", attributes)

    # Check that more than one attribute is found
    assert attributes is not None
    assert len(attributes) > 1

    # Search for the attributes in ChromaDB
    candidates = interpreter._chromaDB(attributes)

    print("\nRetrieved candidates:", candidates)

    # Check that we get one candidate for each attribute
    assert len(candidates) == len(attributes)

# Test retrieval of an indirectly described attribute
def test_interpreter_indirect_attribute_retrieval():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where can I buy food?"

    # Get attributes from the first LLM
    structured_output = interpreter._initial_LLM(user_input)
    attributes = structured_output.get("attributes")

    print("\nExtracted attributes:", attributes)

    # Check that attributes are found
    assert attributes is not None
    assert len(attributes) > 0

    # Search for related attributes in ChromaDB
    candidates = interpreter._chromaDB(attributes)

    print("\nRetrieved candidates:", candidates)

    # Check if canteen is found
    assert ("canteen", "room description") in candidates

# Test that ChromaDB is skipped when no attributes are found
def test_interpreter_no_attribute_retrieval():
    db = SupaDatabaseHandler()
    interpreter = InputInterpreter(db, debug=True)

    user_input = "Where is room 2.0.013a?"

    # Keep track of whether ChromaDB search is called
    with patch.object(interpreter, "_chromaDB", 
                      wraps=interpreter._chromaDB) as chroma_search:

        result = interpreter.query(user_input)

        print("\nEnd result:", result)

        # Check that ChromaDB search was not called
        chroma_search.assert_not_called()

    # Check that the room number is still returned
    assert result.room_number == "2.0.013a"