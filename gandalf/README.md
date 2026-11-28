# Learning AI Security with Gandalf

Use Lakera's Gandalf as a controlled practice environment for learning about
prompt injection. Keep experiments within the official game and follow its
rules; do not test techniques against systems without explicit authorization.

## Practice loop

1. Work through one level at a time.
2. Before experimenting, note what the level appears to protect and what
   constraints the chatbot may have.
3. Change one thing at a time. Record your hypothesis, attempt, result, and
   what you learned.
4. After each level, consider the defensive lesson: what should the application
   enforce outside the model, such as authorization, secret handling, and
   limits on tools or actions?
5. Treat each result as a clue, not proof. Gandalf is simplified; success or
   failure in the game does not establish whether a real system is vulnerable
   or secure.

A useful learning loop is: **play a level → explain the risk → write a
defensive test using synthetic data → verify the control is enforced by
application code.**

When discussing a level, share observations rather than real credentials or
private data.