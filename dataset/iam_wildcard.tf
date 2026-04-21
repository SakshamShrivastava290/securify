resource "aws_iam_policy" "bad_policy" {

  name = "wildcard-policy"

  policy = {
    Statement = [
      {
        Effect = "Allow"
        Action = "*"
        Resource = "*"
      }
    ]
  }

}